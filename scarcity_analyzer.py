#!/usr/bin/env python3
"""
Positional Scarcity Analysis for Fantasy Basketball Draft
Tracks position availability and scarcity in real-time
"""

import json
from collections import defaultdict

def load_data():
    """Load necessary data files"""
    with open('players_database.json', 'r') as f:
        players_db = json.load(f)
    
    with open('team_tracker.json', 'r') as f:
        team_data = json.load(f)
    
    return players_db, team_data

def get_drafted_players():
    """Get list of all drafted players from team tracker"""
    _, team_data = load_data()
    return team_data['my_team']['players']

def analyze_positional_scarcity(draft_history=None):
    """
    Analyze positional scarcity across the draft
    
    Returns:
        dict: Scarcity analysis by position
    """
    players_db, team_data = load_data()
    
    # Get all drafted players (from my team + draft history)
    drafted_names = set(team_data['my_team']['players'])
    
    # Add draft history if provided (from API)
    if draft_history:
        for pick in draft_history:
            drafted_names.add(pick['player_name'])
    
    # Count by position
    position_stats = {
        'PG': {'drafted': 0, 'available': 0, 'total': 0},
        'SG': {'drafted': 0, 'available': 0, 'total': 0},
        'SF': {'drafted': 0, 'available': 0, 'total': 0},
        'PF': {'drafted': 0, 'available': 0, 'total': 0},
        'C': {'drafted': 0, 'available': 0, 'total': 0}
    }
    
    # Count players by position
    for player in players_db:
        positions = player.get('position', '').split(',')
        positions = [p.strip() for p in positions]
        
        # Each player counted for their primary position
        primary_pos = positions[0] if positions else 'UTIL'
        
        if primary_pos in position_stats:
            position_stats[primary_pos]['total'] += 1
            
            if player['name'] in drafted_names:
                position_stats[primary_pos]['drafted'] += 1
            else:
                position_stats[primary_pos]['available'] += 1
    
    # Calculate scarcity scores and ratings
    for pos, stats in position_stats.items():
        if stats['total'] > 0:
            # Scarcity score: what % has been drafted
            stats['scarcity_pct'] = (stats['drafted'] / stats['total']) * 100
            
            # Scarcity rating
            if stats['scarcity_pct'] > 40:
                stats['scarcity_level'] = 'high'
                stats['scarcity_label'] = '🔴 SCARCE'
            elif stats['scarcity_pct'] > 25:
                stats['scarcity_level'] = 'medium'
                stats['scarcity_label'] = '🟡 Medium'
            else:
                stats['scarcity_level'] = 'low'
                stats['scarcity_label'] = '🟢 Plenty'
    
    # Add your roster breakdown
    my_positions = defaultdict(int)
    for player_name in team_data['my_team']['players']:
        player = next((p for p in players_db if p['name'] == player_name), None)
        if player:
            positions = player.get('position', '').split(',')
            primary_pos = positions[0].strip() if positions else 'UTIL'
            if primary_pos in my_positions or primary_pos in ['PG', 'SG', 'SF', 'PF', 'C']:
                my_positions[primary_pos] += 1
    
    # Add roster counts to position stats
    for pos in position_stats:
        position_stats[pos]['my_count'] = my_positions.get(pos, 0)
        position_stats[pos]['need_priority'] = position_stats[pos]['my_count'] == 0
    
    return position_stats

def calculate_scarcity_bonus(player, draft_history=None):
    """
    Calculate bonus points for positional scarcity
    
    Args:
        player: Player dict
        draft_history: List of drafted players (optional)
    
    Returns:
        float: Scarcity bonus score
    """
    scarcity_data = analyze_positional_scarcity(draft_history)
    
    # Get player's primary position
    positions = player.get('position', '').split(',')
    primary_pos = positions[0].strip() if positions else None
    
    if not primary_pos or primary_pos not in scarcity_data:
        return 0.0
    
    pos_stats = scarcity_data[primary_pos]
    bonus = 0.0
    
    # High scarcity bonus
    if pos_stats['scarcity_level'] == 'high':
        bonus += 2.0
        
        # Extra bonus if you don't have this position yet
        if pos_stats['need_priority']:
            bonus += 1.5
    
    # Medium scarcity bonus
    elif pos_stats['scarcity_level'] == 'medium':
        bonus += 1.0
        
        if pos_stats['need_priority']:
            bonus += 0.75
    
    return bonus

def detect_position_run(draft_history, window=6):
    """
    Detect if a position run is happening
    
    Args:
        draft_history: List of recent picks
        window: Number of recent picks to analyze
    
    Returns:
        dict: Position run info or None
    """
    if len(draft_history) < 4:
        return None
    
    recent_picks = draft_history[-window:]
    
    # Count positions in recent picks
    position_counts = defaultdict(int)
    
    players_db, _ = load_data()
    
    for pick in recent_picks:
        player = next((p for p in players_db if p['name'] == pick['player_name']), None)
        if player:
            positions = player.get('position', '').split(',')
            primary_pos = positions[0].strip() if positions else None
            if primary_pos:
                position_counts[primary_pos] += 1
    
    # Check for runs (3+ players at same position in window)
    for pos, count in position_counts.items():
        if count >= 3:
            return {
                'position': pos,
                'count': count,
                'window': window,
                'alert': f"🚨 {pos} RUN! {count} {pos}s in last {window} picks"
            }
    
    return None

if __name__ == '__main__':
    print("="*80)
    print("📊 POSITIONAL SCARCITY ANALYSIS")
    print("="*80)
    
    scarcity = analyze_positional_scarcity()
    
    for pos, stats in scarcity.items():
        print(f"\n{pos}:")
        print(f"  Total: {stats['total']}")
        print(f"  Drafted: {stats['drafted']}")
        print(f"  Available: {stats['available']}")
        print(f"  Scarcity: {stats['scarcity_pct']:.1f}% {stats['scarcity_label']}")
        print(f"  Your roster: {stats['my_count']}")
        if stats['need_priority']:
            print(f"  ⚠️ PRIORITY - You need this position!")

