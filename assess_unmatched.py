import json

# Load datasets
print("📂 Loading datasets...")
with open('unmatched_players.json', 'r') as f:
    unmatched = json.load(f)

with open('players_database.json', 'r') as f:
    all_players = json.load(f)

print(f"✓ Loaded {len(unmatched)} unmatched players")
print(f"✓ Loaded {len(all_players)} total players\n")

# Create lookup dict for projections
player_lookup = {p['name']: p for p in all_players}

# Calculate value for unmatched players
unmatched_with_value = []

for player in unmatched:
    name = player['name']

    # Find projections
    if name in player_lookup:
        proj = player_lookup[name]['projections']
        draft_info = player_lookup[name].get('draft_info', {})

        # Calculate rough value score (counting stats matter for fantasy)
        value_score = (
            proj['pts'] +
            proj['reb'] +
            proj['ast'] +
            proj['stl'] * 2 +  # Steals weighted higher (scarce)
            proj['blk'] * 2 +  # Blocks weighted higher (scarce)
            proj['three_pm'] * 1.5 -  # 3PM weighted moderately
            proj['to'] * 0.5  # Turnovers hurt (penalty)
        )

        unmatched_with_value.append({
            'name': name,
            'team': player['team'],
            'position': player['position'],
            'value_score': value_score,
            'adp': draft_info.get('adp', 999),  # 999 if no ADP
            'projections': {
                'games': proj['games_played'],
                'pts': proj['pts'],
                'reb': proj['reb'],
                'ast': proj['ast'],
                'stl': proj['stl'],
                'blk': proj['blk'],
                'three_pm': proj['three_pm'],
                'to': proj['to']
            },
            'best_yahoo_match': player['best_match'],
            'match_confidence': player['confidence']
        })

# Sort by value score (descending)
unmatched_with_value.sort(key=lambda x: x['value_score'], reverse=True)

# Display results
print("="*100)
print("🎯 TOP 20 MOST VALUABLE UNMATCHED PLAYERS")
print("="*100)
print(f"{'#':<4} {'Name':<25} {'Team':<6} {'Pos':<8} {'ADP':<6} {'Value':<8} {'PTS':<7} {'REB':<7} {'AST':<7}")
print("-"*100)

for i, player in enumerate(unmatched_with_value[:20], 1):
    adp_str = f"{player['adp']:.1f}" if player['adp'] < 999 else "N/A"
    draftable_flag = "🔥" if player['adp'] < 100 else ""

    print(f"{i:<4} {player['name'][:24]:<25} {player['team']:<6} {player['position']:<8} "
          f"{adp_str:<6} {player['value_score']:<8.0f} "
          f"{player['projections']['pts']:<7.0f} "
          f"{player['projections']['reb']:<7.0f} "
          f"{player['projections']['ast']:<7.0f} {draftable_flag}")

print("="*100)

# Analyze draftable players (ADP < 150)
draftable_unmatched = [p for p in unmatched_with_value if p['adp'] < 150]

if draftable_unmatched:
    print(f"\n⚠️  CRITICAL: {len(draftable_unmatched)} DRAFTABLE PLAYERS ARE UNMATCHED!")
    print("="*100)
    print("🔥 These players have ADP < 150 and should be manually matched:")
    print("-"*100)

    for player in draftable_unmatched:
        print(f"\n• {player['name']} ({player['team']}) - {player['position']}")
        print(f"  ADP: {player['adp']:.1f} | Value: {player['value_score']:.0f}")
        print(f"  Projections: {player['projections']['pts']:.0f} PTS, "
              f"{player['projections']['reb']:.0f} REB, "
              f"{player['projections']['ast']:.0f} AST")
        print(f"  Best Yahoo match: {player['best_yahoo_match']} "
              f"({player['match_confidence']:.1%} confidence)")
else:
    print(f"\n✅ GOOD NEWS: No high-value draftable players (ADP < 150) are unmatched!")
    print("   All important players for your draft have Yahoo IDs.")

print("\n" + "="*100)
print("💡 RECOMMENDATION:")
if draftable_unmatched:
    print("   Manually review and match the players with ADP < 150 above.")
    print("   The rest are deep bench/waiver wire players you can ignore for now.")
else:
    print("   Your dataset is ready for draft day! 🎉")
    print("   The 74 unmatched players are all deep bench guys (ADP > 150).")
print("="*100)
