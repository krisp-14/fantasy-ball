import json
import unicodedata
from difflib import SequenceMatcher

def normalize_name(name):
    """Normalize name by removing accents, converting to lowercase, and stripping extra spaces"""
    # Remove accents
    nfkd = unicodedata.normalize('NFKD', name)
    name_no_accent = ''.join([c for c in nfkd if not unicodedata.combining(c)])

    # Lowercase and strip
    return name_no_accent.lower().strip()

def similarity_score(name1, name2):
    """Calculate similarity between two names (0-1 scale)"""
    return SequenceMatcher(None, normalize_name(name1), normalize_name(name2)).ratio()

def match_players(hashtag_player, yahoo_players):
    """
    Find best match for a Hashtag player in Yahoo's list
    Returns (yahoo_player_id, confidence_score, matched_name)
    """
    best_match = None
    best_score = 0
    best_matched_name = None

    hashtag_name_norm = normalize_name(hashtag_player['name'])
    hashtag_team = hashtag_player['team']
    hashtag_positions = set(hashtag_player['position'].split(','))

    for yahoo_player in yahoo_players:
        # Calculate name similarity
        name_score = similarity_score(hashtag_player['name'], yahoo_player['name'])

        # Boost score if team matches
        team_bonus = 0.2 if yahoo_player['team'] == hashtag_team else 0

        # Boost score if position matches
        yahoo_positions = set(yahoo_player['position'].split(','))
        position_match = bool(hashtag_positions & yahoo_positions)
        position_bonus = 0.1 if position_match else 0

        # Combined score
        total_score = name_score + team_bonus + position_bonus

        if total_score > best_score:
            best_score = total_score
            best_match = yahoo_player['player_id']
            best_matched_name = yahoo_player['name']

    return (best_match, best_score, best_matched_name)

# Load datasets
print("📂 Loading datasets...")
with open('yahoo_players.json', 'r') as f:
    yahoo_players = json.load(f)

with open('players_database.json', 'r') as f:
    hashtag_players = json.load(f)

print(f"✓ Loaded {len(yahoo_players)} Yahoo players")
print(f"✓ Loaded {len(hashtag_players)} Hashtag projections")

# Match players
print("\n🔍 Matching players...")
matched_count = 0
unmatched_players = []
match_details = []

for i, player in enumerate(hashtag_players):
    yahoo_id, confidence, matched_name = match_players(player, yahoo_players)

    # Consider it a match if confidence is high enough
    if confidence >= 0.85:  # 85% threshold
        player['yahoo_player_id'] = yahoo_id
        matched_count += 1

        # Store first 3 matches for verification
        if len(match_details) < 3:
            match_details.append({
                'hashtag_name': player['name'],
                'yahoo_name': matched_name,
                'yahoo_id': yahoo_id,
                'team': player['team'],
                'position': player['position'],
                'confidence': confidence
            })
    else:
        player['yahoo_player_id'] = None
        unmatched_players.append({
            'name': player['name'],
            'team': player['team'],
            'position': player['position'],
            'best_match': matched_name,
            'confidence': confidence
        })

    # Progress indicator
    if (i + 1) % 50 == 0:
        print(f"  Processed {i + 1}/{len(hashtag_players)} players...")

# Save updated dataset
print("\n💾 Saving updated players_database.json...")
with open('players_database.json', 'w') as f:
    json.dump(hashtag_players, f, indent=2, ensure_ascii=False)

# Report results
print("\n" + "="*80)
print("✅ MATCHING COMPLETE!")
print("="*80)
print(f"\n📊 Match Statistics:")
print(f"  Total Players: {len(hashtag_players)}")
print(f"  Successfully Matched: {matched_count} ({matched_count/len(hashtag_players)*100:.1f}%)")
print(f"  Unmatched: {len(unmatched_players)} ({len(unmatched_players)/len(hashtag_players)*100:.1f}%)")

print("\n" + "="*80)
print("✓ SAMPLE MATCHED PLAYERS (Verification):")
print("="*80)
for i, match in enumerate(match_details, 1):
    print(f"\n{i}. {match['hashtag_name']} → {match['yahoo_name']}")
    print(f"   Yahoo ID: {match['yahoo_id']}")
    print(f"   Team: {match['team']} | Position: {match['position']}")
    print(f"   Confidence: {match['confidence']:.2%}")

if unmatched_players:
    print("\n" + "="*80)
    print("⚠️  UNMATCHED PLAYERS (First 10 for review):")
    print("="*80)
    for i, player in enumerate(unmatched_players[:10], 1):
        print(f"\n{i}. {player['name']} ({player['team']}) - {player['position']}")
        print(f"   Best match: {player['best_match']} (confidence: {player['confidence']:.2%})")

    # Save full unmatched list for review
    with open('unmatched_players.json', 'w') as f:
        json.dump(unmatched_players, f, indent=2, ensure_ascii=False)
    print(f"\n💾 Full unmatched list saved to: unmatched_players.json")

print("\n" + "="*80)
print("✅ Updated players_database.json with Yahoo player IDs!")
print("="*80)
