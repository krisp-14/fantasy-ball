#!/usr/bin/env python3
"""
Test script for the Draft Assistant API
Run the API server first: python3 api_server.py
Then run this script: python3 test_api.py
"""

import requests
import json

BASE_URL = "http://localhost:5001/api"

def test_endpoint(name, method, endpoint, data=None):
    """Test an API endpoint"""
    url = f"{BASE_URL}{endpoint}"

    try:
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)

        print(f"\n{'='*80}")
        print(f"TEST: {name}")
        print(f"{'='*80}")
        print(f"Method: {method} {endpoint}")
        print(f"Status: {response.status_code}")

        if response.status_code == 200:
            result = response.json()
            print(f"Response: {json.dumps(result, indent=2)[:500]}...")  # First 500 chars
            print("✅ PASSED")
        else:
            print(f"❌ FAILED: {response.text}")

        return response

    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return None

if __name__ == "__main__":
    print("="*80)
    print("🏀 DRAFT ASSISTANT API TESTS")
    print("="*80)
    print("Make sure the API server is running: python3 api_server.py")
    print()

    # Test 1: Health check
    test_endpoint("Health Check", "GET", "/health")

    # Test 2: Get team
    test_endpoint("Get Team State", "GET", "/team")

    # Test 3: Get recommendations
    test_endpoint("Get Recommendations (top 5)", "GET", "/recommendations?top_n=5")

    # Test 4: Search players
    test_endpoint("Search for 'Jokic'", "GET", "/search?query=Jokic")

    # Test 5: Get category balance
    test_endpoint("Get Category Balance", "GET", "/category-balance")

    # Test 6: Get alerts
    test_endpoint("Get Draft Alerts", "GET", "/alerts")

    # Test 7: Get player details
    test_endpoint("Get Player: Nikola Jokic", "GET", "/players/Nikola Jokic")

    # Test 8: Recent picks
    test_endpoint("Get Recent Picks", "GET", "/draft/recent-picks?limit=5")

    print("\n" + "="*80)
    print("TESTS COMPLETE")
    print("="*80)
