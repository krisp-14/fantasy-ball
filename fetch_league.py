import json
from yahoo_oauth import OAuth2

# Load OAuth credentials
with open('oauth2.json', 'r') as f:
    creds = json.load(f)

# Authenticate
print("🔐 Authenticating with Yahoo...")
oauth = OAuth2(
    consumer_key=creds['consumer_key'],
    consumer_secret=creds['consumer_secret']
)

# Fetch user's games
print("📡 Fetching your fantasy games...")
games_response = oauth.session.get(
    'https://fantasysports.yahooapis.com/fantasy/v2/users;use_login=1/games?format=json'
)

if games_response.status_code != 200:
    print(f"❌ Failed to fetch games: {games_response.status_code}")
    print(games_response.text)
    exit(1)

games_data = games_response.json()

# Parse games to find NBA basketball
print("\n" + "="*60)
print("🏀 YOUR FANTASY BASKETBALL LEAGUES")
print("="*60 + "\n")

try:
    games = games_data['fantasy_content']['users']['0']['user'][1]['games']
    game_count = games['count']

    # Find NBA game for 2025 season
    nba_game_key = None
    for i in range(int(game_count)):
        game = games[str(i)]['game'][0]
        if game['code'] == 'nba' and game['season'] == '2025':
            nba_game_key = game['game_key']
            print(f"✅ Found NBA Fantasy Basketball - Season: {game['season']}")
            break

    if not nba_game_key:
        print("❌ No NBA fantasy basketball games found for 2025 season")
        exit(1)

    # Fetch leagues for this game
    print(f"\n📋 Fetching leagues for game: {nba_game_key}...")
    leagues_response = oauth.session.get(
        f'https://fantasysports.yahooapis.com/fantasy/v2/users;use_login=1/games;game_keys={nba_game_key}/leagues?format=json'
    )

    if leagues_response.status_code != 200:
        print(f"❌ Failed to fetch leagues: {leagues_response.status_code}")
        print(leagues_response.text)
        exit(1)

    leagues_data = leagues_response.json()

    # Parse league info
    leagues_list = leagues_data['fantasy_content']['users']['0']['user'][1]['games']['0']['game'][1]['leagues']
    league_count = leagues_list['count']

    print(f"\n📊 Found {league_count} league(s) for 2025 season\n")

    target_league_name = "Fantasy B-Ball 2025/26"
    found_target_league = False
    league_info = {}

    for i in range(int(league_count)):
        league = leagues_list[str(i)]['league'][0]

        league_key = league['league_key']
        league_name = league['name']
        num_teams = league['num_teams']
        scoring_type = league['scoring_type']
        draft_status = league.get('draft_status', 'Unknown')
        season = league.get('season', 'Unknown')

        # Check if this is the target league
        if league_name == target_league_name:
            found_target_league = True

            print(f"🎯 FOUND YOUR LEAGUE: {league_name}")
            print(f"  🔑 Key: {league_key}")
            print(f"  👥 Teams: {num_teams}")
            print(f"  📈 Scoring: {scoring_type}")
            print(f"  📅 Draft Status: {draft_status}")
            print(f"  🗓️  Season: {season}")

            # Fetch team details for this league
            print(f"\n🔍 Fetching your team details...")
            team_response = oauth.session.get(
                f'https://fantasysports.yahooapis.com/fantasy/v2/league/{league_key}/teams?format=json'
            )

            if team_response.status_code == 200:
                team_data = team_response.json()
                teams = team_data['fantasy_content']['league'][1]['teams']
                team_count = teams['count']

                # Find your team
                for j in range(int(team_count)):
                    team = teams[str(j)]['team'][0]
                    # Check if this is your team (owned by you)
                    for item in team:
                        if isinstance(item, dict) and 'name' in item:
                            team_name = item['name']
                            if team_name == "Kris's Breathtaking Team":
                                print(f"  🏆 Your Team: {team_name}")
                                # Get more team details
                                for detail in team:
                                    if isinstance(detail, dict):
                                        if 'team_key' in detail:
                                            print(f"  🔑 Team Key: {detail['team_key']}")
                                        if 'waiver_priority' in detail:
                                            print(f"  📋 Waiver Priority: {detail['waiver_priority']}")
                                        if 'draft_position' in detail:
                                            print(f"  🎲 Draft Position: {detail['draft_position']}")
                                break

            # Save league info
            league_info = {
                'game_key': nba_game_key,
                'league_key': league_key,
                'league_name': league_name,
                'num_teams': num_teams,
                'scoring_type': scoring_type,
                'draft_status': draft_status,
                'season': season
            }

            with open('league_keys.json', 'w') as f:
                json.dump(league_info, f, indent=2)

            print("\n" + "="*60)
            print(f"✅ SUCCESS! Saved league info to league_keys.json")
            print("="*60)
            break

    if not found_target_league:
        print(f"❌ League '{target_league_name}' not found in 2025 season")
        print(f"\nAvailable leagues:")
        for i in range(int(league_count)):
            league = leagues_list[str(i)]['league'][0]
            print(f"  - {league['name']}")

except Exception as e:
    print(f"❌ Error parsing data: {e}")
    print("\nRaw response data:")
    print(json.dumps(games_data, indent=2))
