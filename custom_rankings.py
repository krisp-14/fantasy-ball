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

# Fetch league settings
print(f"📡 Fetching scoring settings for: {league_info['league_name']}...")
settings_response = oauth.session.get(
    f'https://fantasysports.yahooapis.com/fantasy/v2/league/{league_key}/settings?format=json'
)

if settings_response.status_code != 200:
    print(f"❌ Failed to fetch settings: {settings_response.status_code}")
    print(settings_response.text)
    exit(1)

settings_data = settings_response.json()

print("\n" + "="*80)
print("⚙️  YOUR LEAGUE SCORING SETTINGS")
print("="*80 + "\n")

try:
    league_settings = settings_data['fantasy_content']['league'][1]['settings'][0]

    # Get scoring type
    scoring_type = league_info.get('scoring_type', 'unknown')
    print(f"📊 Scoring Type: {scoring_type}")

    # Parse stat categories and modifiers
    stat_categories = league_settings.get('stat_categories', {}).get('stats', [])

    print(f"\n📈 Stat Categories ({len(stat_categories)} total):\n")

    stat_modifiers = {}

    for stat in stat_categories:
        stat_info = stat['stat']
        stat_id = stat_info['stat_id']
        stat_name = stat_info['display_name']

        # Get stat modifier (points per stat)
        if 'value' in stat_info:
            modifier = float(stat_info['value'])
        else:
            modifier = 1.0  # Default for category leagues

        stat_modifiers[stat_id] = {
            'name': stat_name,
            'modifier': modifier
        }

        print(f"  {stat_name:<30} (ID: {stat_id:<3}) = {modifier:>6} points")

    print("\n" + "="*80)

    # Save scoring settings
    scoring_config = {
        'scoring_type': scoring_type,
        'stat_modifiers': stat_modifiers
    }

    with open('scoring_settings.json', 'w') as f:
        json.dump(scoring_config, f, indent=2)

    print("✅ Saved scoring settings to scoring_settings.json")

    # Now calculate custom player values
    print("\n" + "="*80)
    print("🧮 CALCULATING CUSTOM PLAYER VALUES")
    print("="*80 + "\n")

    # Load players
    with open('players.json', 'r') as f:
        players = json.load(f)

    print(f"Loaded {len(players)} players...")

    # Calculate value for each player
    for player in players:
        total_value = 0
        player_stats = player.get('stats', {})

        # Calculate value based on league scoring
        for stat_id, stat_value in player_stats.items():
            if stat_id in stat_modifiers:
                modifier = stat_modifiers[stat_id]['modifier']
                try:
                    value = float(stat_value) * modifier
                    total_value += value
                except (ValueError, TypeError):
                    pass

        player['custom_value'] = round(total_value, 2)

    # Sort players by custom value
    players_sorted = sorted(players, key=lambda x: x.get('custom_value', 0), reverse=True)

    # Display comparison
    print("\n" + "="*80)
    print("🏆 TOP 50 PLAYERS - CUSTOM RANKINGS")
    print("="*80)
    print(f"{'New':<5} {'Old':<5} {'Name':<25} {'Team':<6} {'Pos':<10} {'Value':<10}")
    print("-"*80)

    for new_rank, player in enumerate(players_sorted[:50], 1):
        # Find original rank (index in original list + 1)
        old_rank = next((i+1 for i, p in enumerate(players) if p['player_id'] == player['player_id']), '?')

        name = player['name'][:24]
        team = player['team']
        position = player['position']
        value = player['custom_value']

        # Show movement indicator
        if old_rank != '?':
            diff = old_rank - new_rank
            if diff > 0:
                indicator = f"↑{diff}"
            elif diff < 0:
                indicator = f"↓{abs(diff)}"
            else:
                indicator = "—"
        else:
            indicator = ""

        print(f"{new_rank:<5} {old_rank:<5} {name:<25} {team:<6} {position:<10} {value:<10.2f}")

    print("="*80)

    # Save ranked players
    with open('ranked_players.json', 'w') as f:
        json.dump(players_sorted, f, indent=2)

    print(f"\n✅ Saved custom rankings to ranked_players.json")
    print("\nℹ️  Rankings now reflect YOUR league's specific scoring system!")

except Exception as e:
    print(f"❌ Error: {e}")
    print("\nDebug - Settings structure:")
    print(json.dumps(settings_data, indent=2)[:3000])
