from flask import Flask, jsonify, request
from flask_cors import CORS
import json
from difflib import SequenceMatcher
import team_manager
from recommendation_engine import get_recommendations, get_next_pick_targets
from injury_scraper import get_injuries, update_player_injuries
from scarcity_analyzer import analyze_positional_scarcity, detect_position_run

app = Flask(__name__)
CORS(app)

# Global data storage
players_db = []
team_state = {}
league_avg = {}
draft_history = []

def load_json(filename):
    """Load JSON file"""
    with open(filename, 'r') as f:
        return json.load(f)

def save_json(filename, data):
    """Save JSON file"""
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)

def load_all_data():
    """Load all data files on startup"""
    global players_db, team_state, league_avg

    players_db = load_json('players_database.json')
    team_state = load_json('team_tracker.json')
    league_avg = load_json('league_averages.json')

    print(f"✅ Loaded {len(players_db)} players")
    print(f"✅ Loaded team state ({len(team_state['my_team']['players'])} players)")
    print(f"✅ Loaded league averages ({len(league_avg)} categories)")

def fuzzy_search(players, query, limit=20):
    """Search players by name with fuzzy matching"""
    if not query:
        return players[:limit]

    query_lower = query.lower()
    matches = []

    for player in players:
        name_lower = player['name'].lower()

        # Exact match
        if query_lower == name_lower:
            matches.append((player, 1.0))
        # Contains match
        elif query_lower in name_lower:
            matches.append((player, 0.9))
        # Fuzzy match
        else:
            ratio = SequenceMatcher(None, query_lower, name_lower).ratio()
            if ratio > 0.6:
                matches.append((player, ratio))

    # Sort by match score
    matches.sort(key=lambda x: x[1], reverse=True)

    return [m[0] for m in matches[:limit]]

def detect_position_runs(recent_picks, window=5):
    """Detect if multiple players of same position drafted recently"""
    if len(recent_picks) < 3:
        return None

    last_picks = recent_picks[-window:]
    position_counts = {}

    for pick in last_picks:
        pos = pick.get('position', '').split(',')[0]
        position_counts[pos] = position_counts.get(pos, 0) + 1

    # Check if any position appears 3+ times
    for pos, count in position_counts.items():
        if count >= 3:
            return pos

    return None

def detect_value_picks(available_players, current_pick):
    """Find players with ADP significantly lower than current pick"""
    value_picks = []

    for player in available_players:
        adp = player.get('draft_info', {}).get('adp', 999)

        # Value if ADP is at least 20 picks earlier
        if adp < current_pick - 20 and adp < 150:
            value_picks.append({
                'name': player['name'],
                'adp': adp,
                'current_pick': current_pick,
                'value_delta': current_pick - adp
            })

    # Sort by value delta
    value_picks.sort(key=lambda x: x['value_delta'], reverse=True)

    return value_picks[:5]

def get_team_summary_data():
    """Get team summary data"""
    team_state = load_json('team_tracker.json')

    num_players = len(team_state['my_team']['players'])
    
    # Get draft timing info
    draft_config = team_state.get('draft_config', {})
    my_picks = draft_config.get('my_picks', [])
    current_pick = team_state.get('current_overall_pick', 1)
    
    # Find next pick
    next_pick = None
    for pick in my_picks:
        if pick >= current_pick:
            next_pick = pick
            break
    
    picks_until_next = next_pick - current_pick if next_pick else 0

    summary = {
        'players': team_state['my_team']['players'],
        'roster_spots': team_state['my_team']['roster_spots'],
        'picks_made': team_state['picks_made'],
        'current_overall_pick': current_pick,
        'next_pick': next_pick,
        'picks_until_next': picks_until_next,
        'my_pick_schedule': my_picks,
        'category_balance': {}
    }

    if num_players > 0:
        # Calculate category balance
        for cat, strength in team_state['my_team']['category_strength'].items():
            avg_z = team_state['my_team']['category_z_scores'][cat] / num_players

            summary['category_balance'][cat] = {
                'strength': strength,
                'avg_z_score': round(avg_z, 2),
                'label': {
                    2: "Very Strong",
                    1: "Strong",
                    0: "Average",
                    -1: "Weak",
                    -2: "Very Weak"
                }[strength]
            }

    return summary

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'players_loaded': len(players_db),
        'team_size': len(team_state['my_team']['players']),
        'draft_picks': len(draft_history)
    })

@app.route('/api/players', methods=['GET'])
def get_all_players():
    """Get all players with optional filters"""
    try:
        # Get query params
        position = request.args.get('position')
        search = request.args.get('search')
        limit = int(request.args.get('limit', 100))

        # Filter players
        filtered = players_db.copy()

        if position:
            filtered = [p for p in filtered if position in p.get('position', '')]

        if search:
            filtered = fuzzy_search(filtered, search, limit)
        else:
            filtered = filtered[:limit]

        return jsonify(filtered)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/players/<player_name>', methods=['GET'])
def get_player(player_name):
    """Get detailed info for a specific player"""
    try:
        player = next((p for p in players_db if p['name'].lower() == player_name.lower()), None)

        if not player:
            return jsonify({'error': 'Player not found'}), 404

        return jsonify(player)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/recommendations', methods=['GET'])
def get_recommendations_api():
    """Get personalized recommendations for current team"""
    try:
        top_n = int(request.args.get('top_n', 20))

        # Get recommendations from recommendation_engine.py
        recs = get_recommendations(top_n)

        return jsonify(recs)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/team', methods=['GET'])
def get_team():
    """Get current team state"""
    try:
        summary = get_team_summary_data()
        return jsonify(summary)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/team/add-player', methods=['POST'])
def add_player_api():
    """Draft a player to your team"""
    try:
        data = request.json
        player_name = data.get('player_name')

        if not player_name:
            return jsonify({'error': 'player_name required'}), 400

        # Add player using team_manager
        success = team_manager.add_player(player_name)

        if not success:
            return jsonify({'error': 'Failed to add player'}), 400

        # Reload team state
        global team_state
        team_state = load_json('team_tracker.json')

        # Add to draft history
        player = next((p for p in players_db if p['name'] == player_name), None)
        if player:
            draft_history.append({
                'player_name': player_name,
                'team': 'My Team',
                'position': player.get('position', ''),
                'pick_number': team_state['picks_made']
            })

        return jsonify({
            'success': True,
            'player': player_name,
            'team_summary': get_team_summary_data()
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/team/remove-player', methods=['POST'])
def remove_player_api():
    """Remove a player from team (undo pick)"""
    try:
        data = request.json
        player_name = data.get('player_name')

        if not player_name:
            return jsonify({'error': 'player_name required'}), 400

        team_state = load_json('team_tracker.json')

        if player_name not in team_state['my_team']['players']:
            return jsonify({'error': 'Player not on team'}), 400

        # Find player
        player = next((p for p in players_db if p['name'] == player_name), None)
        if not player:
            return jsonify({'error': 'Player not found'}), 404

        # Remove from team
        team_state['my_team']['players'].remove(player_name)
        team_state['picks_made'] -= 1

        # Recalculate Z-scores and totals
        for cat in team_state['my_team']['category_z_scores'].keys():
            team_state['my_team']['category_z_scores'][cat] -= player['z_scores'][cat]

        # Update totals
        projections = player['projections']
        totals = team_state['my_team']['category_totals']

        if projections['fg_pct'] > 0:
            totals['fg_pct_sum'] -= projections['fg_pct']
            totals['fg_pct_count'] -= 1

        if projections['ft_pct'] > 0:
            totals['ft_pct_sum'] -= projections['ft_pct']
            totals['ft_pct_count'] -= 1

        totals['three_pm'] -= projections['three_pm']
        totals['pts'] -= projections['pts']
        totals['reb'] -= projections['reb']
        totals['ast'] -= projections['ast']
        totals['stl'] -= projections['stl']
        totals['blk'] -= projections['blk']
        totals['to'] -= projections['to']

        # Recalculate strength
        team_manager.calculate_category_strength(team_state)

        # Save
        save_json('team_tracker.json', team_state)

        # Remove from draft history
        global draft_history
        draft_history = [p for p in draft_history if p['player_name'] != player_name]

        return jsonify({
            'success': True,
            'player_removed': player_name,
            'team_summary': get_team_summary_data()
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/draft/mark-drafted', methods=['POST'])
def mark_drafted():
    """Mark a player as drafted by another team"""
    try:
        data = request.json
        player_name = data.get('player_name')
        team_name = data.get('team', 'Other Team')

        if not player_name:
            return jsonify({'error': 'player_name required'}), 400

        # Find player
        player = next((p for p in players_db if p['name'] == player_name), None)
        if not player:
            return jsonify({'error': 'Player not found'}), 404

        # Add to draft history
        draft_history.append({
            'player_name': player_name,
            'team': team_name,
            'position': player.get('position', ''),
            'pick_number': len(draft_history) + 1
        })
        
        # Auto-increment current overall pick
        team_state = load_json('team_tracker.json')
        team_state['current_overall_pick'] = team_state.get('current_overall_pick', 1) + 1
        save_json('team_tracker.json', team_state)

        return jsonify({
            'success': True,
            'player': player_name,
            'team': team_name,
            'pick_number': len(draft_history)
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/draft/recent-picks', methods=['GET'])
def get_recent_picks():
    """Get recent draft picks"""
    try:
        limit = int(request.args.get('limit', 10))
        recent = draft_history[-limit:]
        recent.reverse()  # Most recent first

        return jsonify(recent)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    """Get draft alerts"""
    try:
        alerts = []

        # Position run detection
        position_run = detect_position_runs(draft_history)
        if position_run:
            alerts.append({
                'type': 'position_run',
                'message': f"⚠️ {position_run} run detected! Consider other positions.",
                'severity': 'warning'
            })

        # Value picks detection
        current_pick = len(draft_history) + 1
        available = [p for p in players_db if p['name'] not in team_state['my_team']['players']
                     and p['name'] not in [d['player_name'] for d in draft_history]]

        value_picks = detect_value_picks(available, current_pick)

        for pick in value_picks:
            alerts.append({
                'type': 'value',
                'message': f"🔥 {pick['name']} (ADP {pick['adp']:.0f}) still available at pick {current_pick}!",
                'severity': 'info',
                'player': pick['name']
            })

        return jsonify(alerts)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/search', methods=['GET'])
def search_players():
    """Search for players"""
    try:
        query = request.args.get('query', '')
        limit = int(request.args.get('limit', 20))

        results = fuzzy_search(players_db, query, limit)

        return jsonify(results)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/category-balance', methods=['GET'])
def get_category_balance():
    """Get current team's category balance"""
    try:
        team_state = load_json('team_tracker.json')
        num_players = len(team_state['my_team']['players'])

        if num_players == 0:
            return jsonify({'message': 'No players on team yet'})

        balance = {}

        for cat in team_state['my_team']['category_z_scores'].keys():
            avg_z = team_state['my_team']['category_z_scores'][cat] / num_players
            strength = team_state['my_team']['category_strength'][cat]

            balance[cat] = {
                'avg_z_score': round(avg_z, 2),
                'strength': strength,
                'total_z': round(team_state['my_team']['category_z_scores'][cat], 2)
            }

        return jsonify(balance)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export-team', methods=['GET'])
def export_team():
    """Export team data"""
    try:
        team_state = load_json('team_tracker.json')
        return jsonify(team_state)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/reset', methods=['POST'])
def reset_draft():
    """Reset draft (clear team and history)"""
    try:
        # Reset team tracker
        team_state = {
            "my_team": {
                "players": [],
                "roster_spots": {"PG": 0, "SG": 0, "SF": 0, "PF": 0, "C": 0, "UTIL": 0, "BENCH": 0},
                "category_totals": {
                    "fg_pct_sum": 0, "fg_pct_count": 0, "ft_pct_sum": 0, "ft_pct_count": 0,
                    "three_pm": 0, "pts": 0, "reb": 0, "ast": 0, "stl": 0, "blk": 0, "to": 0
                },
                "category_z_scores": {
                    "fg_pct": 0, "ft_pct": 0, "three_pm": 0, "pts": 0,
                    "reb": 0, "ast": 0, "stl": 0, "blk": 0, "to": 0
                },
                "category_strength": {
                    "fg_pct": 0, "ft_pct": 0, "three_pm": 0, "pts": 0,
                    "reb": 0, "ast": 0, "stl": 0, "blk": 0, "to": 0
                }
            },
            "picks_made": 0,
            "next_pick": 4
        }

        save_json('team_tracker.json', team_state)

        # Clear draft history
        global draft_history
        draft_history = []

        return jsonify({'success': True, 'message': 'Draft reset successfully'})

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/update-current-pick', methods=['POST'])
def update_current_pick():
    """Update the current overall pick number"""
    try:
        data = request.json
        new_pick = data.get('current_pick')
        
        if not new_pick:
            return jsonify({'error': 'current_pick required'}), 400
        
        team_state = load_json('team_tracker.json')
        team_state['current_overall_pick'] = int(new_pick)
        save_json('team_tracker.json', team_state)
        
        return jsonify({
            'success': True,
            'current_pick': new_pick,
            'message': f'Updated to pick #{new_pick}'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/scarcity-analysis', methods=['GET'])
def get_scarcity_analysis():
    """Get positional scarcity analysis"""
    try:
        # Analyze scarcity including draft history
        scarcity_data = analyze_positional_scarcity(draft_history)
        
        # Detect position runs
        position_run = detect_position_run(draft_history)
        
        return jsonify({
            'scarcity': scarcity_data,
            'position_run': position_run
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/next-pick-targets', methods=['GET'])
def get_next_pick_targets_api():
    """Get top 5 targets specifically for your next pick"""
    try:
        targets = get_next_pick_targets(top_n=5)
        
        return jsonify(targets)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/refresh-injuries', methods=['POST'])
def refresh_injuries():
    """
    Scrape latest injuries from ESPN and update player database
    """
    try:
        print("\n🏥 Refreshing injury data from ESPN...")

        # Force fresh scrape
        injuries = get_injuries()

        # Update player database
        updated_count = update_player_injuries()

        # Reload players_db in memory
        global players_db
        players_db = load_json('players_database.json')

        print(f"✅ Updated {updated_count} players with injury data")

        # Count by status
        status_counts = {}
        for injury in injuries:
            status = injury.get('status', 'Unknown')
            status_counts[status] = status_counts.get(status, 0) + 1

        return jsonify({
            'success': True,
            'injuries_found': len(injuries),
            'players_updated': updated_count,
            'status_counts': status_counts,
            'message': f"Updated {updated_count} players with injury data"
        })

    except Exception as e:
        print(f"❌ Error refreshing injuries: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("="*80)
    print("🏀 FANTASY BASKETBALL DRAFT ASSISTANT API")
    print("="*80)

    # Load data
    load_all_data()

    # Load initial injury data on startup
    try:
        print("🏥 Loading initial injury data...")
        update_player_injuries()
        print("✅ Injury data loaded")
    except Exception as e:
        print(f"⚠️ Could not load initial injuries: {e}")

    print("\n📡 Starting Flask server on http://localhost:5001")
    print("📋 Available endpoints:")
    print("   GET  /api/health - Health check")
    print("   GET  /api/players - Get all players")
    print("   GET  /api/players/<name> - Get player details")
    print("   GET  /api/recommendations - Get recommendations")
    print("   GET  /api/team - Get team state")
    print("   POST /api/team/add-player - Add player to team")
    print("   POST /api/team/remove-player - Remove player from team")
    print("   POST /api/draft/mark-drafted - Mark player as drafted")
    print("   GET  /api/draft/recent-picks - Get recent picks")
    print("   GET  /api/alerts - Get draft alerts")
    print("   GET  /api/search - Search players")
    print("   GET  /api/category-balance - Get category balance")
    print("   GET  /api/export-team - Export team data")
    print("   POST /api/reset - Reset draft")
    print("="*80)
    print()

    app.run(debug=True, port=5001)
