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

print(f"📡 Fetching players for league: {league_info['league_name']}...")
print("⏳ This may take a minute...\n")

# Fetch players - Yahoo API returns 25 players per request
# We'll fetch the top 50 by making 2 requests
all_players = []

for page in range(2):
    start = page * 25
    print(f"Fetching players {start+1}-{start+25}...")

    # Use sort=AR (average rank) to get Yahoo's ranked players
    # Fetch average season stats from 2024 (last complete season)
    players_response = oauth.session.get(
        f'https://fantasysports.yahooapis.com/fantasy/v2/league/{league_key}/players;start={start};count=25;sort=AR/stats;type=season;season=2024?format=json'
    )

    if players_response.status_code != 200:
        print(f"❌ Failed to fetch players: {players_response.status_code}")
        print(players_response.text)
        exit(1)

    players_data = players_response.json()

    try:
        players = players_data['fantasy_content']['league'][1]['players']
        player_count = int(players['count'])

        for i in range(player_count):
            player_data = players[str(i)]['player']

            # Parse player info - it's a list of dicts
            player_id = None
            player_name = None
            team = 'FA'
            position = 'N/A'

            # player_data[0] contains all the player metadata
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

            # Parse stats from player_data[1]
            stats_dict = {}
            if len(player_data) > 1 and 'player_stats' in player_data[1]:
                player_stats = player_data[1]['player_stats'].get('stats', [])
                for stat in player_stats:
                    stat_id = stat['stat']['stat_id']
                    stat_value = stat['stat']['value']
                    # Skip empty/dash values
                    if stat_value != '-' and stat_value != '-/-':
                        stats_dict[stat_id] = stat_value

            # Debug: print first player's stats to see what we're getting
            if i == 0 and page == 0:
                print(f"\nDEBUG - First player ({player_name}) stats:")
                print(f"  Raw stats: {stats_dict}")
                if not stats_dict or all(v in ['-', '-/-', ''] for v in stats_dict.values()):
                    print("  ⚠️  WARNING: No valid stats found - projections may not be available yet")

            player_obj = {
                'player_id': player_id,
                'name': player_name,
                'team': team,
                'position': position,
                'stats': stats_dict
            }

            all_players.append(player_obj)

    except Exception as e:
        print(f"❌ Error parsing players data: {e}")
        print("\nDebug - First player structure:")
        if 'fantasy_content' in players_data:
            try:
                first_player = players_data['fantasy_content']['league'][1]['players']['0']['player']
                print(json.dumps(first_player, indent=2))
            except:
                print(json.dumps(players_data, indent=2)[:2000])
        exit(1)

# Save all players to file
with open('players.json', 'w') as f:
    json.dump(all_players, f, indent=2)

print(f"\n✅ Fetched {len(all_players)} players")
print("="*80)
print("🏀 TOP 50 NBA PLAYERS")
print("="*80)
print(f"{'Rank':<6} {'Name':<25} {'Team':<6} {'Pos':<10}")
print("-"*80)

for idx, player in enumerate(all_players, 1):
    name = player['name'][:24]  # Truncate long names
    team = player['team']
    position = player['position']

    print(f"{idx:<6} {name:<25} {team:<6} {position:<10}")

print("="*80)
print(f"\n💾 Saved {len(all_players)} players to players.json")
print("\nℹ️  Note: These players are ranked by Yahoo's default rankings for your league.")
