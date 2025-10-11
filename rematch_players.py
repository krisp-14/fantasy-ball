import json
import unicodedata
from difflib import SequenceMatcher

def normalize_name(name):
    """Normalize name by removing accents, converting to lowercase"""
    nfkd = unicodedata.normalize('NFKD', name)
    name_no_accent = ''.join([c for c in nfkd if not unicodedata.combining(c)])
    return name_no_accent.lower().strip()

def name_similarity(name1, name2):
    """Calculate pure name similarity (0-1)"""
    return SequenceMatcher(None, normalize_name(name1), normalize_name(name2)).ratio()

def find_best_match(hashtag_player, yahoo_players):
    """
    Find best match based primarily on name similarity
    Returns (yahoo_player_id, confidence, matched_name, matched_team)
    """
    best_match = None
    best_score = 0
    best_matched_name = None
    best_matched_team = None

    hashtag_positions = set(hashtag_player['position'].split(',')) if hashtag_player['position'] else set()

    for yahoo_player in yahoo_players:
        # Pure name similarity
        name_score = name_similarity(hashtag_player['name'], yahoo_player['name'])

        # Small position boost for tiebreaking
        yahoo_positions = set(yahoo_player['position'].split(','))
        position_match = bool(hashtag_positions & yahoo_positions)
        position_bonus = 0.05 if position_match else 0

        total_score = name_score + position_bonus

        if total_score > best_score:
            best_score = total_score
            best_match = yahoo_player['player_id']
            best_matched_name = yahoo_player['name']
            best_matched_team = yahoo_player['team']

    return (best_match, best_score, best_matched_name, best_matched_team)

# Load datasets
print("📂 Loading datasets...")
with open('yahoo_players.json', 'r') as f:
    yahoo_players = json.load(f)

with open('players_database.json', 'r') as f:
    all_players = json.load(f)

with open('unmatched_players.json', 'r') as f:
    currently_unmatched = json.load(f)

print(f"✓ Loaded {len(yahoo_players)} Yahoo players")
print(f"✓ Loaded {len(all_players)} total players")
print(f"✓ Currently unmatched: {len(currently_unmatched)}")

# Build lookup for currently unmatched players
unmatched_names = {p['name'] for p in currently_unmatched}

# Create lookup for players_database
player_lookup = {p['name']: i for i, p in enumerate(all_players)}

# Re-match with relaxed criteria
print("\n🔍 Re-matching with name-only algorithm (90% threshold)...")
new_matches = []
still_unmatched = []

for player_info in currently_unmatched:
    name = player_info['name']

    # Find player in database
    if name not in player_lookup:
        continue

    player_idx = player_lookup[name]
    player = all_players[player_idx]

    # Try to find match
    yahoo_id, confidence, matched_name, matched_team = find_best_match(player_info, yahoo_players)

    if confidence >= 0.90:  # 90% name similarity threshold
        # Update player with Yahoo ID
        all_players[player_idx]['yahoo_player_id'] = yahoo_id

        new_matches.append({
            'hashtag_name': name,
            'yahoo_name': matched_name,
            'yahoo_id': yahoo_id,
            'hashtag_team': player_info['team'],
            'yahoo_team': matched_team,
            'team_match': player_info['team'] == matched_team,
            'position': player_info['position'],
            'confidence': confidence
        })
    else:
        still_unmatched.append(player_info)

# Save updated database
print("\n💾 Saving updated players_database.json...")
with open('players_database.json', 'w') as f:
    json.dump(all_players, f, indent=2, ensure_ascii=False)

# Save new unmatched list
with open('unmatched_players.json', 'w') as f:
    json.dump(still_unmatched, f, indent=2, ensure_ascii=False)

# Report results
print("\n" + "="*100)
print("✅ RE-MATCHING COMPLETE!")
print("="*100)

print(f"\n📊 Before/After Statistics:")
print(f"  Previously unmatched: {len(currently_unmatched)}")
print(f"  New matches found: {len(new_matches)}")
print(f"  Still unmatched: {len(still_unmatched)}")
print(f"  Improvement: {len(new_matches)} players ({len(new_matches)/len(currently_unmatched)*100:.1f}%)")

total_matched = len(all_players) - len(still_unmatched)
print(f"\n  Total matched now: {total_matched}/{len(all_players)} ({total_matched/len(all_players)*100:.1f}%)")

if new_matches:
    print("\n" + "="*100)
    print(f"🎯 NEW MATCHES FOUND ({len(new_matches)}):")
    print("="*100)
    print(f"{'#':<4} {'Hashtag Name':<25} {'→':<3} {'Yahoo Name':<25} {'Team Match':<12} {'Conf.':<8}")
    print("-"*100)

    for i, match in enumerate(new_matches[:20], 1):  # Show first 20
        team_status = "✓ Same" if match['team_match'] else f"{match['hashtag_team']}→{match['yahoo_team']}"
        conf_str = f"{match['confidence']:.1%}"

        print(f"{i:<4} {match['hashtag_name'][:24]:<25} {'→':<3} "
              f"{match['yahoo_name'][:24]:<25} {team_status:<12} {conf_str:<8}")

    if len(new_matches) > 20:
        print(f"\n... and {len(new_matches) - 20} more matches")

    # Highlight high-value matches
    print("\n" + "="*100)
    print("🔥 HIGH-VALUE PLAYERS NOW MATCHED:")
    print("="*100)

    # Check if any high-value players got matched
    high_value_matched = []
    for match in new_matches:
        # Find in database
        if match['hashtag_name'] in player_lookup:
            player = all_players[player_lookup[match['hashtag_name']]]
            adp = player.get('draft_info', {}).get('adp', 999)
            if adp < 150:
                high_value_matched.append({
                    'name': match['hashtag_name'],
                    'yahoo_id': match['yahoo_id'],
                    'adp': adp,
                    'team_change': f"{match['hashtag_team']} → {match['yahoo_team']}" if not match['team_match'] else "Same"
                })

    if high_value_matched:
        for player in high_value_matched:
            print(f"  • {player['name']}")
            print(f"    Yahoo ID: {player['yahoo_id']} | ADP: {player['adp']:.1f} | Team: {player['team_change']}")
    else:
        print("  None (all new matches are deep bench players)")

print("\n" + "="*100)
print("✅ Updated files:")
print("  - players_database.json (with new Yahoo IDs)")
print("  - unmatched_players.json (updated list)")
print("="*100)
