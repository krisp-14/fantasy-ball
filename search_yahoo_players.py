import json

# Load Yahoo players
print("📂 Loading yahoo_players_full.json...")
with open('yahoo_players_full.json', 'r') as f:
    yahoo_players = json.load(f)

print(f"✓ Loaded {len(yahoo_players)} Yahoo players\n")

# Search for partial name matches
print("="*80)
print("🔍 SEARCHING FOR CRITICAL PLAYERS")
print("="*80)

# Search for Barnes
print("\n1. Searching for 'Barnes' in names:")
print("-"*80)
barnes_matches = [p for p in yahoo_players if 'barnes' in p['name'].lower()]
if barnes_matches:
    for player in barnes_matches:
        print(f"   {player['name']:<30} {player['team']:<6} {player['position']:<10} ID: {player['player_id']}")
else:
    print("   No matches found")

# Search for Ball (exclude Lonzo)
print("\n2. Searching for 'Ball' in names (excluding Lonzo):")
print("-"*80)
ball_matches = [p for p in yahoo_players if 'ball' in p['name'].lower() and 'lonzo' not in p['name'].lower()]
if ball_matches:
    for player in ball_matches:
        print(f"   {player['name']:<30} {player['team']:<6} {player['position']:<10} ID: {player['player_id']}")
else:
    print("   No matches found")

# Search for Turner
print("\n3. Searching for 'Turner' in names:")
print("-"*80)
turner_matches = [p for p in yahoo_players if 'turner' in p['name'].lower()]
if turner_matches:
    for player in turner_matches:
        print(f"   {player['name']:<30} {player['team']:<6} {player['position']:<10} ID: {player['player_id']}")
else:
    print("   No matches found")

# Search by team
print("\n" + "="*80)
print("🏀 SEARCHING BY TEAM")
print("="*80)

# Toronto players
print("\n1. Toronto Raptors (TOR) players:")
print("-"*80)
tor_players = [p for p in yahoo_players if p['team'] == 'TOR']
if tor_players:
    for player in tor_players:
        print(f"   {player['name']:<30} {player['team']:<6} {player['position']:<10} ID: {player['player_id']}")
else:
    print("   No Toronto players found")

# Charlotte players
print("\n2. Charlotte Hornets (CHA) players:")
print("-"*80)
cha_players = [p for p in yahoo_players if p['team'] == 'CHA']
if cha_players:
    for player in cha_players:
        print(f"   {player['name']:<30} {player['team']:<6} {player['position']:<10} ID: {player['player_id']}")
else:
    print("   No Charlotte players found")

# Milwaukee players
print("\n3. Milwaukee Bucks (MIL) players:")
print("-"*80)
mil_players = [p for p in yahoo_players if p['team'] == 'MIL']
if mil_players:
    for player in mil_players:
        print(f"   {player['name']:<30} {player['team']:<6} {player['position']:<10} ID: {player['player_id']}")
else:
    print("   No Milwaukee players found")

# Summary
print("\n" + "="*80)
print("📊 SEARCH SUMMARY")
print("="*80)
print(f"Players with 'Barnes': {len(barnes_matches)}")
print(f"Players with 'Ball' (excl. Lonzo): {len(ball_matches)}")
print(f"Players with 'Turner': {len(turner_matches)}")
print(f"Toronto players: {len(tor_players)}")
print(f"Charlotte players: {len(cha_players)}")
print(f"Milwaukee players: {len(mil_players)}")

# Check for exact matches
print("\n" + "="*80)
print("✅ EXACT MATCH CHECK")
print("="*80)

scottie = next((p for p in yahoo_players if 'scottie barnes' in p['name'].lower()), None)
lamelo = next((p for p in yahoo_players if 'lamelo' in p['name'].lower()), None)
myles = next((p for p in yahoo_players if 'myles turner' in p['name'].lower()), None)

if scottie:
    print(f"✓ Scottie Barnes FOUND: {scottie['name']} ({scottie['team']}) - ID: {scottie['player_id']}")
else:
    print("✗ Scottie Barnes NOT FOUND in Yahoo dataset")

if lamelo:
    print(f"✓ LaMelo Ball FOUND: {lamelo['name']} ({lamelo['team']}) - ID: {lamelo['player_id']}")
else:
    print("✗ LaMelo Ball NOT FOUND in Yahoo dataset")

if myles:
    print(f"✓ Myles Turner FOUND: {myles['name']} ({myles['team']}) - ID: {myles['player_id']}")
else:
    print("✗ Myles Turner NOT FOUND in Yahoo dataset")

print("="*80)
