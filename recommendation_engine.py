import json
from team_manager import load_data, save_team_data
from llm_service import generate_player_insight
from scarcity_analyzer import calculate_scarcity_bonus

def get_available_players():
    """Get list of players not yet on my team"""
    players_db, team_data = load_data()

    my_players = set(team_data['my_team']['players'])
    available = [p for p in players_db if p['name'] not in my_players]

    return available

def calculate_category_fit_bonus(player, team_data):
    """Calculate bonus based on how well player fills team's category needs"""
    bonus = 0.0
    num_players = len(team_data['my_team']['players'])

    if num_players == 0:
        return 0.0

    category_strength = team_data['my_team']['category_strength']

    for cat in category_strength.keys():
        team_strength = category_strength[cat]
        player_z = player['z_scores'][cat]

        # If team is WEAK in this category
        if team_strength == -1:  # Weak
            if player_z >= 1.0:  # Player is strong
                bonus += 1.5

        elif team_strength == -2:  # Very weak
            if player_z >= 1.0:  # Player is strong
                bonus += 2.5  # Premium for critical needs

        # If team is already STRONG (diminishing returns)
        elif team_strength >= 1:  # Strong or very strong
            if player_z >= 1.0:  # Player also strong
                bonus += 0.5  # Small bonus, but not as valuable

    return bonus

def calculate_pick_urgency(player, team_data):
    """
    Calculate urgency based on if player will be available at next pick
    Returns: (urgency_score, urgency_level, picks_until_next)
    """
    draft_config = team_data.get('draft_config', {})
    my_picks = draft_config.get('my_picks', [])
    current_pick = team_data.get('current_overall_pick', 1)
    
    # Find next pick
    next_pick = None
    for pick in my_picks:
        if pick > current_pick:
            next_pick = pick
            break
    
    if not next_pick:
        return 0.0, "last_round", 0
    
    picks_until_next = next_pick - current_pick
    player_adp = player.get('draft_info', {}).get('adp', 999)
    
    # If player's ADP is before next pick, urgency increases
    if player_adp < current_pick:
        # Player should already be gone - very low urgency (likely gone)
        urgency_score = -2.0
        urgency_level = "likely_gone"
    elif player_adp <= next_pick:
        # Player's ADP falls between now and next pick - HIGH URGENCY
        urgency_score = 3.0
        urgency_level = "high"
    elif player_adp <= next_pick + 12:
        # Might not make it back - MEDIUM URGENCY
        urgency_score = 1.5
        urgency_level = "medium"
    else:
        # Should be available at next pick - LOW URGENCY
        urgency_score = 0.0
        urgency_level = "low"
    
    return urgency_score, urgency_level, picks_until_next

def calculate_position_need_bonus(player, team_data):
    """Calculate bonus based on roster position needs"""
    bonus = 0.0
    roster_spots = team_data['my_team']['roster_spots']

    # Get player's positions (they may have multiple)
    player_positions = player.get('position', '').split(',')
    player_positions = [p.strip() for p in player_positions]

    # Check if we need any of their positions
    for pos in ['PG', 'SG', 'SF', 'PF', 'C']:
        if roster_spots[pos] == 0 and pos in player_positions:
            # We need this position and player can fill it
            bonus += 2.0
            break  # Only count once

    # If all starting positions filled, slight bonus for UTIL eligibility
    starting_filled = all(roster_spots[pos] > 0 for pos in ['PG', 'SG', 'SF', 'PF', 'C'])
    if starting_filled and roster_spots['UTIL'] < 5:
        bonus += 0.5

    return bonus

def get_recommendation_reason(player, team_data, category_bonus, position_bonus):
    """Generate explanation for why player is recommended"""
    reasons = []

    # Position needs
    roster_spots = team_data['my_team']['roster_spots']
    player_positions = player.get('position', '').split(',')
    player_positions = [p.strip() for p in player_positions]

    for pos in ['PG', 'SG', 'SF', 'PF', 'C']:
        if roster_spots[pos] == 0 and pos in player_positions:
            reasons.append(f"Fills {pos} need")
            break

    # Category needs
    if len(team_data['my_team']['players']) > 0:
        category_strength = team_data['my_team']['category_strength']
        weak_cats_filled = []

        for cat, strength in category_strength.items():
            if strength <= -1:  # Weak or very weak
                player_z = player['z_scores'][cat]
                if player_z >= 1.0:  # Player is strong in this category
                    cat_display = cat.upper().replace('_', ' ')
                    weak_cats_filled.append(cat_display)

        if weak_cats_filled:
            if len(weak_cats_filled) <= 2:
                reasons.append(f"Strong in {', '.join(weak_cats_filled)}")
            else:
                reasons.append(f"Strong in {len(weak_cats_filled)} weak categories")

    # If no specific reasons, mention their top strength
    if not reasons:
        # Find their best category
        best_cat = max(player['z_scores'].items(), key=lambda x: x[1])
        if best_cat[1] >= 1.5:
            cat_display = best_cat[0].upper().replace('_', ' ')
            reasons.append(f"Elite {cat_display} ({best_cat[1]:.1f})")

    return " • ".join(reasons) if reasons else "Well-rounded player"

def get_recommendations(top_n=20):
    """Get top N recommended players based on team needs"""
    available = get_available_players()
    _, team_data = load_data()

    recommendations = []

    for player in available:
        # A. Start with adjusted_value
        base_score = player.get('adjusted_value', 0)

        # B. Category fit bonus
        category_bonus = calculate_category_fit_bonus(player, team_data)

        # C. Position need bonus
        position_bonus = calculate_position_need_bonus(player, team_data)

        # D. Pick urgency bonus (considers draft timing)
        urgency_score, urgency_level, picks_until_next = calculate_pick_urgency(player, team_data)

        # E. Scarcity bonus (NEW - considers positional scarcity)
        scarcity_score = calculate_scarcity_bonus(player)

        # Total recommendation score
        rec_score = base_score + category_bonus + position_bonus + urgency_score + scarcity_score

        # Generate reason
        reason = get_recommendation_reason(player, team_data, category_bonus, position_bonus)

        recommendations.append({
            'name': player['name'],
            'position': player.get('position', ''),
            'adjusted_value': base_score,
            'recommendation_score': round(rec_score, 2),
            'category_bonus': round(category_bonus, 2),
            'position_bonus': round(position_bonus, 2),
            'urgency_score': round(urgency_score, 2),
            'scarcity_score': round(scarcity_score, 2),
            'urgency_level': urgency_level,
            'picks_until_next': picks_until_next,
            'adp': player.get('draft_info', {}).get('adp', 999),
            'reason': reason,
            'value_rank': player['value_rank'],
            'adjusted_rank': player['adjusted_rank'],
            'injury_status': player.get('injury_status'),
            'injury_description': player.get('injury_description')
        })

    # Sort by recommendation score (descending)
    recommendations.sort(key=lambda x: x['recommendation_score'], reverse=True)

    # Add AI insights for top 10 recommendations (to save time/cost)
    top_recommendations = recommendations[:min(top_n, len(recommendations))]
    
    for i, rec in enumerate(top_recommendations[:10]):
        # Find the full player object
        player = next((p for p in available if p['name'] == rec['name']), None)
        if player:
            ai_insight = generate_player_insight(player, team_data, rec['reason'])
            rec['ai_insight'] = ai_insight
        else:
            rec['ai_insight'] = None
    
    # Add None for remaining recommendations
    for rec in top_recommendations[10:]:
        rec['ai_insight'] = None

    return top_recommendations

def show_recommendations(top_n=20):
    """Display top N recommendations"""
    recs = get_recommendations(top_n)

    _, team_data = load_data()
    num_players = len(team_data['my_team']['players'])

    print("="*100)
    print(f"TOP {top_n} RECOMMENDATIONS FOR YOUR TEAM ({num_players} players drafted)")
    print("="*100)
    print(f"{'Rank':<6} {'Name':<25} {'Pos':<10} {'Rec Score':<12} {'Base':<8} {'Why Recommended':<35}")
    print("-"*100)

    for i, rec in enumerate(recs, 1):
        print(f"{i:<6} {rec['name'][:24]:<25} {rec['position'][:9]:<10} "
              f"{rec['recommendation_score']:<12.2f} {rec['adjusted_value']:<8.2f} "
              f"{rec['reason'][:34]}")

    print("="*100)

def get_next_pick_targets(top_n=5):
    """
    Get top N player targets specifically for your NEXT pick
    Filters by ADP range appropriate for that pick
    """
    available = get_available_players()
    _, team_data = load_data()
    
    # Find next pick
    draft_config = team_data.get('draft_config', {})
    my_picks = draft_config.get('my_picks', [])
    current_pick = team_data.get('current_overall_pick', 1)
    
    next_pick = None
    for pick in my_picks:
        if pick > current_pick:
            next_pick = pick
            break
    
    if not next_pick:
        # Last round, just return normal recommendations
        return get_recommendations(top_n)
    
    # Filter players by ADP range around next pick
    adp_min = max(1, next_pick - 10)  # 10 picks before
    adp_max = next_pick + 10  # 10 picks after
    
    candidates = []
    for player in available:
        adp = player.get('draft_info', {}).get('adp', 999)
        if adp_min <= adp <= adp_max:
            candidates.append(player)
    
    # Score candidates using same logic
    targets = []
    for player in candidates:
        base_score = player.get('adjusted_value', 0)
        category_bonus = calculate_category_fit_bonus(player, team_data)
        position_bonus = calculate_position_need_bonus(player, team_data)
        scarcity_score = calculate_scarcity_bonus(player)
        
        # Don't use urgency score here - we're targeting next pick specifically
        rec_score = base_score + category_bonus + position_bonus + scarcity_score
        
        reason = get_recommendation_reason(player, team_data, category_bonus, position_bonus)
        
        targets.append({
            'name': player['name'],
            'position': player.get('position', ''),
            'adjusted_value': base_score,
            'recommendation_score': round(rec_score, 2),
            'category_bonus': round(category_bonus, 2),
            'position_bonus': round(position_bonus, 2),
            'scarcity_score': round(scarcity_score, 2),
            'adp': player.get('draft_info', {}).get('adp', 999),
            'reason': reason,
            'value_rank': player['value_rank'],
            'adjusted_rank': player['adjusted_rank'],
            'injury_status': player.get('injury_status'),
            'injury_description': player.get('injury_description'),
            'target_pick': next_pick
        })
    
    # Sort by recommendation score
    targets.sort(key=lambda x: x['recommendation_score'], reverse=True)
    
    return targets[:top_n]

if __name__ == "__main__":
    # Test with current team
    print("Current team status:")
    print("-" * 80)

    _, team_data = load_data()
    print(f"Players on team: {', '.join(team_data['my_team']['players'])}")
    print(f"Picks made: {team_data['picks_made']}")

    print("\n")
    show_recommendations(20)
