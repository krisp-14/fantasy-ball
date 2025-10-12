#!/usr/bin/env python3
"""
NBA Injury Data Scraper
Fetches current injury information from ESPN's NBA injury report
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime
import json
import re

def normalize_status(status_text):
    """Normalize injury status to standard format"""
    if not status_text:
        return "Unknown"

    status_lower = status_text.lower().strip()

    # Map various status formats to standard ones
    if 'out' in status_lower:
        return "Out"
    elif 'day-to-day' in status_lower or 'gtd' in status_lower or 'day to day' in status_lower:
        return "DTD"
    elif 'questionable' in status_lower:
        return "Questionable"
    elif 'probable' in status_lower:
        return "Probable"
    elif 'doubtful' in status_lower:
        return "Out"  # Treat doubtful as Out
    else:
        return status_text.title()

def extract_team_abbr(team_text):
    """Extract team abbreviation from team text"""
    if not team_text:
        return "UNK"

    # Common team abbreviations mapping
    team_map = {
        'atlanta': 'ATL', 'boston': 'BOS', 'brooklyn': 'BKN', 'charlotte': 'CHA',
        'chicago': 'CHI', 'cleveland': 'CLE', 'dallas': 'DAL', 'denver': 'DEN',
        'detroit': 'DET', 'golden state': 'GSW', 'houston': 'HOU', 'indiana': 'IND',
        'la clippers': 'LAC', 'la lakers': 'LAL', 'memphis': 'MEM', 'miami': 'MIA',
        'milwaukee': 'MIL', 'minnesota': 'MIN', 'new orleans': 'NOP', 'new york': 'NYK',
        'oklahoma city': 'OKC', 'orlando': 'ORL', 'philadelphia': 'PHI', 'phoenix': 'PHX',
        'portland': 'POR', 'sacramento': 'SAC', 'san antonio': 'SAS', 'toronto': 'TOR',
        'utah': 'UTA', 'washington': 'WAS'
    }

    team_lower = team_text.lower().strip()

    # Try to find team in mapping
    for key, abbr in team_map.items():
        if key in team_lower:
            return abbr

    # If not found, try to extract abbreviation (usually 2-3 uppercase letters)
    abbr_match = re.search(r'\b([A-Z]{2,3})\b', team_text)
    if abbr_match:
        return abbr_match.group(1)

    return team_text[:3].upper()

def scrape_injuries():
    """Scrape injury data from ESPN"""
    url = "https://www.espn.com/nba/injuries"
    injuries = []

    try:
        print(f"📡 Fetching injury data from {url}...")

        # Set headers to mimic browser request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        print(f"✅ Successfully fetched page (status: {response.status_code})")

        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')

        # ESPN uses different structures, try multiple selectors
        # Method 1: Look for injury tables
        injury_tables = soup.find_all('div', class_='ResponsiveTable')

        if not injury_tables:
            # Method 2: Look for alternative structure
            injury_tables = soup.find_all('table', class_='injuries')

        if not injury_tables:
            # Method 3: Generic table search
            injury_tables = soup.find_all('table')

        print(f"🔍 Found {len(injury_tables)} potential injury tables")

        for table in injury_tables:
            # Look for team header (ESPN uses Table__Title div)
            team_header = table.find_previous('div', class_='Table__Title')
            if not team_header:
                # Try finding parent ResponsiveTable and looking for header there
                responsive = table.find_parent('div', class_='ResponsiveTable')
                if responsive:
                    team_header = responsive.find('div', class_='Table__Title')
            if not team_header:
                team_header = table.find_previous('h2')

            team_name = team_header.get_text(strip=True) if team_header else "Unknown"
            team_abbr = extract_team_abbr(team_name)

            # Find all data rows (skip header row)
            rows = table.find_all('tr', class_='Table__TR')

            for row in rows:
                cols = row.find_all('td')

                # ESPN structure: [NAME, POS, EST. RETURN DATE, STATUS, COMMENT]
                if len(cols) >= 5:
                    # Column 0: Player name
                    name_cell = cols[0]
                    name_link = name_cell.find('a')
                    player_name = name_link.get_text(strip=True) if name_link else name_cell.get_text(strip=True)

                    # Skip if it's a header row
                    if player_name.lower() in ['name', 'player', 'date']:
                        continue

                    # Column 1: Position
                    position = cols[1].get_text(strip=True) if len(cols) > 1 else "Unknown"

                    # Column 2: Est. Return Date
                    return_date = cols[2].get_text(strip=True) if len(cols) > 2 else ""

                    # Column 3: STATUS (this is the injury status we need!)
                    status = cols[3].get_text(strip=True) if len(cols) > 3 else "Unknown"
                    status = normalize_status(status)

                    # Column 4: Comment (injury description)
                    injury_desc = cols[4].get_text(strip=True) if len(cols) > 4 else "Unknown"

                    # Extract just the injury type from the comment (usually first part before colon)
                    if ':' in injury_desc:
                        injury_parts = injury_desc.split(':', 1)
                        # Try to extract injury from first part or second part
                        injury_type = injury_parts[0].strip()
                        if not any(month in injury_type for month in ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']):
                            injury_desc = injury_type
                        else:
                            # Date is in first part, extract from description
                            full_desc = injury_parts[1].strip()
                            # Look for injury terms in parentheses
                            injury_match = re.search(r'\(([^)]+)\)', full_desc)
                            if injury_match:
                                injury_desc = injury_match.group(1)

                    # Use current date for scraping timestamp
                    date_str = datetime.now().strftime("%Y-%m-%d")

                    # Add to injuries list
                    if player_name and player_name.strip():
                        injuries.append({
                            "name": player_name,
                            "team": team_abbr,
                            "position": position,
                            "status": status,
                            "description": injury_desc,
                            "return_date": return_date,
                            "date": date_str,
                            "source": "ESPN",
                            "scraped_at": datetime.now().isoformat()
                        })

        # If no injuries found, try alternative ESPN API
        if len(injuries) == 0:
            print("⚠️  No injuries found in table format, trying alternative method...")
            # Could implement ESPN API call here if needed
            # For now, return empty list

        # Save to file
        with open('injuries_current.json', 'w') as f:
            json.dump(injuries, f, indent=2)

        print(f"✅ Scraped {len(injuries)} injuries")
        print(f"💾 Saved to injuries_current.json")

        # Show sample
        if injuries:
            print("\n📋 Sample injuries:")
            for injury in injuries[:5]:
                print(f"   • {injury['name']} ({injury['team']}) - {injury['status']}: {injury['description']}")

        return injuries

    except requests.exceptions.Timeout:
        print("❌ Error: Request timed out")
        return []

    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return []

    except Exception as e:
        print(f"❌ Error scraping injuries: {e}")
        import traceback
        traceback.print_exc()
        return []

def get_injuries():
    """Get cached injuries or scrape fresh data"""
    try:
        # Try to load from file first
        with open('injuries_current.json', 'r') as f:
            injuries = json.load(f)

            # Check if data is recent (less than 6 hours old)
            if injuries:
                scraped_at = datetime.fromisoformat(injuries[0].get('scraped_at', '2000-01-01'))
                age_hours = (datetime.now() - scraped_at).total_seconds() / 3600

                if age_hours < 6:
                    print(f"ℹ️  Using cached injury data ({age_hours:.1f} hours old)")
                    return injuries

        # If no cache or too old, scrape fresh
        return scrape_injuries()

    except FileNotFoundError:
        # No cache, scrape fresh
        return scrape_injuries()

    except Exception as e:
        print(f"⚠️  Error loading cached injuries: {e}")
        return scrape_injuries()

def update_player_injuries(players_db_path='players_database.json'):
    """Update player database with injury information"""
    try:
        # Load players database
        with open(players_db_path, 'r') as f:
            players = json.load(f)

        # Get current injuries
        injuries = get_injuries()

        # Create injury lookup
        injury_map = {inj['name'].lower(): inj for inj in injuries}

        # Update players
        updated_count = 0
        for player in players:
            player_name_lower = player['name'].lower()

            if player_name_lower in injury_map:
                injury_info = injury_map[player_name_lower]
                player['injury_status'] = injury_info['status']
                player['injury_description'] = injury_info['description']
                player['injury_date'] = injury_info['date']
                updated_count += 1
            else:
                # Clear injury status if not injured
                player['injury_status'] = None
                player['injury_description'] = None
                player['injury_date'] = None

        # Save updated database
        with open(players_db_path, 'w') as f:
            json.dump(players, f, indent=2, ensure_ascii=False)

        print(f"✅ Updated {updated_count} players with injury information")
        return updated_count

    except Exception as e:
        print(f"❌ Error updating player injuries: {e}")
        return 0

if __name__ == '__main__':
    print("="*80)
    print("🏥 NBA INJURY SCRAPER")
    print("="*80)

    # Scrape injuries
    injuries = scrape_injuries()

    print("\n" + "="*80)
    print(f"📊 SUMMARY")
    print("="*80)
    print(f"Total injuries scraped: {len(injuries)}")

    # Show status breakdown
    if injuries:
        status_counts = {}
        for inj in injuries:
            status = inj['status']
            status_counts[status] = status_counts.get(status, 0) + 1

        print("\nInjury status breakdown:")
        for status, count in sorted(status_counts.items(), key=lambda x: x[1], reverse=True):
            print(f"  {status}: {count}")

    # Ask if user wants to update player database
    print("\n" + "="*80)
    response = input("Update players_database.json with injury data? (y/n): ")

    if response.lower() == 'y':
        update_player_injuries()

    print("\n✅ Done!")
