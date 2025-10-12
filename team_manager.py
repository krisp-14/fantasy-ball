import json

def load_data():
    """Load players database and team tracker"""
    with open('players_database.json', 'r') as f:
        players_db = json.load(f)

    with open('team_tracker.json', 'r') as f:
        team_data = json.load(f)

    return players_db, team_data

def save_team_data(team_data):
    """Save team tracker to file"""
    with open('team_tracker.json', 'w') as f:
        json.dump(team_data, f, indent=2)

def find_player(player_name, players_db):
    """Find player by name in database"""
    for player in players_db:
        if player['name'].lower() == player_name.lower():
            return player
    return None

def calculate_category_strength(team_data):
    """Calculate strength for each category based on average Z-score"""
    num_players = len(team_data['my_team']['players'])

    if num_players == 0:
        return

    category_strength = {}

    for cat in team_data['my_team']['category_z_scores'].keys():
        total_z = team_data['my_team']['category_z_scores'][cat]
        avg_z = total_z / num_players

        # Determine strength level
        if avg_z > 2:
            strength = 2  # Very strong
        elif avg_z > 1:
            strength = 1  # Strong
        elif avg_z > -1:
            strength = 0  # Average
        elif avg_z > -2:
            strength = -1  # Weak
        else:
            strength = -2  # Very weak

        category_strength[cat] = strength

    team_data['my_team']['category_strength'] = category_strength

def add_player(player_name):
    """Add a player to the team"""
    players_db, team_data = load_data()

    # Find player
    player = find_player(player_name, players_db)
    if not player:
        print(f"❌ Player '{player_name}' not found in database")
        return False

    # Check if already on team
    if player['name'] in team_data['my_team']['players']:
        print(f"❌ {player['name']} is already on your team")
        return False

    # Add player to team
    team_data['my_team']['players'].append(player['name'])
    team_data['picks_made'] += 1
    
    # Auto-increment current overall pick
    team_data['current_overall_pick'] = team_data.get('current_overall_pick', 1) + 1

    # Update category Z-scores (running totals)
    for cat in team_data['my_team']['category_z_scores'].keys():
        player_z = player['z_scores'][cat]
        team_data['my_team']['category_z_scores'][cat] += player_z

    # Update category totals for raw stats
    projections = player['projections']
    totals = team_data['my_team']['category_totals']

    # For percentages, track sum and count
    if projections['fg_pct'] > 0:
        totals['fg_pct_sum'] += projections['fg_pct']
        totals['fg_pct_count'] += 1

    if projections['ft_pct'] > 0:
        totals['ft_pct_sum'] += projections['ft_pct']
        totals['ft_pct_count'] += 1

    # For counting stats, just sum
    totals['three_pm'] += projections['three_pm']
    totals['pts'] += projections['pts']
    totals['reb'] += projections['reb']
    totals['ast'] += projections['ast']
    totals['stl'] += projections['stl']
    totals['blk'] += projections['blk']
    totals['to'] += projections['to']

    # Recalculate category strength
    calculate_category_strength(team_data)

    # Save updated data
    save_team_data(team_data)

    print(f"✅ Added {player['name']} to your team (Pick #{team_data['picks_made']})")
    print(f"   Value Rank: #{player['value_rank']} | Adjusted Rank: #{player['adjusted_rank']}")
    print(f"   Position: {player['position']} | Total Value: {player['total_value']}")

    return True

def get_team_summary():
    """Show current team strengths and weaknesses"""
    _, team_data = load_data()

    num_players = len(team_data['my_team']['players'])

    if num_players == 0:
        print("Your team is empty. Add players to see category analysis.")
        return

    print("="*80)
    print(f"TEAM SUMMARY ({num_players} players)")
    print("="*80)

    print("\n📋 ROSTER:")
    for i, player_name in enumerate(team_data['my_team']['players'], 1):
        print(f"  {i}. {player_name}")

    print("\n" + "="*80)
    print("CATEGORY STRENGTH ANALYSIS")
    print("="*80)

    strength_labels = {
        2: "💪💪 Very Strong",
        1: "💪 Strong",
        0: "➖ Average",
        -1: "⚠️  Weak",
        -2: "🚨 Very Weak"
    }

    print(f"{'Category':<12} {'Avg Z-Score':<15} {'Strength':<20}")
    print("-"*80)

    for cat, strength in team_data['my_team']['category_strength'].items():
        avg_z = team_data['my_team']['category_z_scores'][cat] / num_players
        cat_display = cat.upper().replace('_', ' ')
        strength_label = strength_labels[strength]

        print(f"{cat_display:<12} {avg_z:>6.2f}          {strength_label}")

    print("="*80)

def get_needed_categories():
    """Return list of weak categories that need improvement"""
    _, team_data = load_data()

    num_players = len(team_data['my_team']['players'])

    if num_players == 0:
        return []

    weak_categories = []

    for cat, strength in team_data['my_team']['category_strength'].items():
        if strength <= -1:  # Weak or very weak
            avg_z = team_data['my_team']['category_z_scores'][cat] / num_players
            weak_categories.append({
                'category': cat,
                'avg_z': avg_z,
                'strength': strength
            })

    # Sort by weakness (most weak first)
    weak_categories.sort(key=lambda x: x['strength'])

    return weak_categories

def show_needed_categories():
    """Display categories that need improvement"""
    weak_cats = get_needed_categories()

    if not weak_cats:
        print("✅ No weak categories! Your team is balanced.")
        return

    print("\n" + "="*80)
    print("🎯 TARGET THESE CATEGORIES IN NEXT PICKS:")
    print("="*80)

    for cat_info in weak_cats:
        cat_display = cat_info['category'].upper().replace('_', ' ')
        strength_label = "🚨 Very Weak" if cat_info['strength'] == -2 else "⚠️  Weak"
        print(f"  • {cat_display:<15} (Avg Z: {cat_info['avg_z']:>6.2f}) - {strength_label}")

    print("="*80)

if __name__ == "__main__":
    # Test by adding Nikola Jokic
    print("="*80)
    print("TESTING: Adding Nikola Jokic to team")
    print("="*80)

    add_player("Nikola Jokic")
    print()
    get_team_summary()
    show_needed_categories()
