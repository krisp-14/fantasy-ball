import json
from yahoo_oauth import OAuth2

# Load OAuth credentials
with open('oauth2.json', 'r') as f:
    creds = json.load(f)

# Load league info
with open('league_keys.json', 'r') as f:
    league_info = json.load(f)

league_key = league_info['league_key']

# Authenticate
print("🔐 Authenticating with Yahoo...")
oauth = OAuth2(
    consumer_key=creds['consumer_key'],
    consumer_secret=creds['consumer_secret']
)

print(f"📡 Fetching ALL NBA players from Yahoo Fantasy API...")
print(f"League: {league_info['league_name']}")
print("⏳ This will take several minutes (fetching 700+ players)...\n")

all_players = []
all_raw_responses = []
batch_size = 25
start = 0
max_players = 1200  # Increased limit to get more depth

while len(all_players) < max_players:
    print(f"Fetching players {start+1}-{start+batch_size}...")

    # Fetch batch of players
    players_response = oauth.session.get(
        f'https://fantasysports.yahooapis.com/fantasy/v2/league/{league_key}/players;start={start};count={batch_size};sort=AR?format=json'
    )

    if players_response.status_code != 200:
        print(f"❌ Failed to fetch players: {players_response.status_code}")
        break

    players_data = players_response.json()
    all_raw_responses.append(players_data)

    try:
        players = players_data['fantasy_content']['league'][1]['players']
        player_count = int(players['count'])

        if player_count == 0:
            print("✅ No more players to fetch")
            break

        # Parse each player
        for i in range(player_count):
            player_data = players[str(i)]['player']

            # Extract player info
            player_id = None
            player_name = None
            team = 'FA'
            position = 'N/A'

            # player_data[0] contains all metadata
            for item in player_data[0]:
                if isinstance(item, dict):
                    if 'player_id' in item:
                        player_id = item['player_id']
                    elif 'name' in item:
                        player_name = item['name']['full']
                    elif 'editorial_team_abbr' in item:
                        team = item['editorial_team_abbr']
                    elif 'display_position' in item:
                        position = item['display_position']

            player_obj = {
                'player_id': player_id,
                'name': player_name,
                'team': team,
                'position': position
            }

            all_players.append(player_obj)

        print(f"  ✓ Fetched {player_count} players (Total: {len(all_players)})")

        # If we got fewer than batch_size, we've reached the end
        if player_count < batch_size:
            print("✅ Reached end of player list")
            break

        start += batch_size

    except Exception as e:
        print(f"❌ Error parsing data: {e}")
        break

# Save raw responses
with open('yahoo_players_raw.json', 'w') as f:
    json.dump(all_raw_responses, f, indent=2)

# Save clean player list
with open('yahoo_players_full.json', 'w') as f:
    json.dump(all_players, f, indent=2)

# Also update yahoo_players.json
with open('yahoo_players.json', 'w') as f:
    json.dump(all_players, f, indent=2)

print("\n" + "="*80)
print(f"✅ SUCCESS! Fetched {len(all_players)} players from Yahoo Fantasy API")
print("="*80)
print(f"💾 Saved raw responses to: yahoo_players_raw.json")
print(f"💾 Saved full player list to: yahoo_players_full.json")
print(f"💾 Updated yahoo_players.json")

print("\n" + "="*80)
print("📊 FIRST 5 PLAYERS (VERIFICATION):")
print("="*80 + "\n")

for i, player in enumerate(all_players[:5], 1):
    print(f"{i}. {player['name']}")
    print(f"   Yahoo ID: {player['player_id']}")
    print(f"   Team: {player['team']}")
    print(f"   Position: {player['position']}")
    print()

print("="*80)
print("📊 LAST 10 PLAYERS (Depth Check):")
print("="*80 + "\n")

for i, player in enumerate(all_players[-10:], len(all_players)-9):
    print(f"{i}. {player['name']} ({player['team']}) - {player['position']}")

print("\n" + "="*80)
print(f"✅ Total Players Fetched: {len(all_players)}")
print(f"   Previous fetch: 500 players")
print(f"   Additional players: {len(all_players) - 500}")
print("="*80)
