import json
from yahoo_oauth import OAuth2

# Load your OAuth credentials from decrypted file
with open('oauth2.json', 'r') as f:
    creds = json.load(f)

# Set up OAuth2 authentication
oauth = OAuth2(
    consumer_key=creds['consumer_key'],
    consumer_secret=creds['consumer_secret']
)

# Test the connection by fetching your fantasy games
response = oauth.session.get(
    'https://fantasysports.yahooapis.com/fantasy/v2/users;use_login=1/games?format=json'
)

# Print the result
if response.status_code == 200:
    data = response.json()
    print("✅ SUCCESS! Connected to Yahoo Fantasy API")
    print(f"Response: {json.dumps(data, indent=2)}")
else:
    print(f"❌ FAILED - Status Code: {response.status_code}")
    print(f"Error: {response.text}")