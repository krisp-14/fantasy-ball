import csv
import json
import re
from datetime import datetime

def parse_stat(value):
    """Parse stat values, handling percentages and complex formats"""
    if not value or value == '-':
        return 0.0

    # Handle percentage format like "0.579(808.1/1394.9)"
    if '(' in value:
        value = value.split('(')[0]

    try:
        return float(value)
    except ValueError:
        return 0.0

def generate_player_id(name, team):
    """Generate a unique player ID from name and team"""
    clean_name = re.sub(r'[^a-z0-9]', '', name.lower())
    return f"{clean_name}_{team.lower()}"

# Read CSV and convert to JSON
input_file = '/Users/KrisPathmanathan/Downloads/hashtag_projections.csv'
output_file = 'players_database.json'

players = []

with open(input_file, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)

    for row in reader:
        player_id = generate_player_id(row['PLAYER'], row['TEAM'])

        player = {
            "player_id": player_id,
            "name": row['PLAYER'],
            "team": row['TEAM'],
            "position": row['POS'],
            "projections": {
                "games_played": int(parse_stat(row['GP'])),
                "fg_pct": parse_stat(row['FG%']),
                "ft_pct": parse_stat(row['FT%']),
                "three_pm": parse_stat(row['3PM']),
                "pts": parse_stat(row['PTS']),
                "reb": parse_stat(row['TREB']),
                "ast": parse_stat(row['AST']),
                "stl": parse_stat(row['STL']),
                "blk": parse_stat(row['BLK']),
                "to": parse_stat(row['TO'])
            },
            "status": {
                "injury_status": "Healthy",
                "last_updated": datetime.now().strftime("%Y-%m-%d")
            },
            "draft_info": {
                "drafted": False,
                "drafted_by": None,
                "adp": parse_stat(row.get('ADP', 0))
            }
        }

        players.append(player)

# Save to JSON
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(players, f, indent=2, ensure_ascii=False)

print(f"✅ Converted {len(players)} players to JSON")
print(f"💾 Saved to {output_file}")
print("\n" + "="*80)
print("📊 FIRST 3 PLAYERS (VERIFICATION):")
print("="*80 + "\n")

for i, player in enumerate(players[:3], 1):
    print(f"{i}. {player['name']} ({player['team']}) - {player['position']}")
    print(f"   Games: {player['projections']['games_played']}")
    print(f"   PTS: {player['projections']['pts']}")
    print(f"   REB: {player['projections']['reb']}")
    print(f"   AST: {player['projections']['ast']}")
    print(f"   FG%: {player['projections']['fg_pct']}")
    print(f"   FT%: {player['projections']['ft_pct']}")
    print(f"   3PM: {player['projections']['three_pm']}")
    print(f"   STL: {player['projections']['stl']}")
    print(f"   BLK: {player['projections']['blk']}")
    print(f"   TO: {player['projections']['to']}")
    print(f"   ADP: {player['draft_info']['adp']}")
    print()

# Validate Jokic
jokic = players[0]
if jokic['projections']['pts'] > 2000:
    print("✅ VALIDATION PASSED: Jokić has", jokic['projections']['pts'], "total points (season totals confirmed)")
else:
    print("⚠️  WARNING: Jokić has", jokic['projections']['pts'], "points (might be per-game averages?)")
