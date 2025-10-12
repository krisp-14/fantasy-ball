#!/usr/bin/env python3
"""
LLM Service for AI-powered draft insights
Supports Gemini and other models via environment variables
"""

import os
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Try to import Gemini
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    print("⚠️  google-generativeai not installed. Run: pip install google-generativeai")

# Configuration
LLM_MODEL = os.getenv('LLM_MODEL', 'gemini-1.5-flash')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')

# Initialize Gemini if available
if GEMINI_AVAILABLE and GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(LLM_MODEL)
    print(f"✅ Gemini API initialized with model: {LLM_MODEL}")
else:
    model = None
    if not GEMINI_API_KEY:
        print("⚠️  GEMINI_API_KEY not set in environment")

def generate_player_insight(player, team_state, reason):
    """
    Generate AI-powered insight for why to draft this player
    
    Args:
        player: Player dict with stats and projections
        team_state: Current team state dict
        reason: Rule-based recommendation reason
    
    Returns:
        str: Natural language insight (2-3 sentences) or None if unavailable
    """
    if not model or not GEMINI_AVAILABLE:
        return None
    
    try:
        # Build context for LLM
        num_players = len(team_state['my_team']['players'])
        
        # Get team's weak categories
        weak_categories = []
        if num_players > 0:
            for cat, strength in team_state['my_team']['category_strength'].items():
                if strength <= -1:
                    weak_categories.append(cat.upper().replace('_', ' '))
        
        # Get player's strong categories
        strong_categories = []
        for cat, z_score in player['z_scores'].items():
            if z_score >= 1.0:
                strong_categories.append(cat.upper().replace('_', ' '))
        
        # Build prompt
        prompt = f"""You are an expert fantasy basketball analyst. Provide a brief, insightful recommendation for drafting this player.

Player: {player['name']}
Position: {player['position']}
Team: {player['team']}

Player's Strong Categories: {', '.join(strong_categories) if strong_categories else 'None'}
Your Team's Weak Categories: {', '.join(weak_categories) if weak_categories else 'None'}
Current Roster Size: {num_players}/13

Rule-based reason: {reason}

Provide a 2-3 sentence insight explaining why this player would be a great addition to the team. Focus on specific stats, fit with team needs, and any strategic advantages. Be concise and actionable."""

        # Generate response
        response = model.generate_content(prompt)
        
        if response and response.text:
            # Clean up response
            insight = response.text.strip()
            return insight
        
        return None
    
    except Exception as e:
        print(f"⚠️  LLM error for {player['name']}: {str(e)}")
        return None

def test_llm_connection():
    """Test if LLM service is working"""
    if not model or not GEMINI_AVAILABLE:
        print("❌ LLM service not available")
        return False
    
    try:
        response = model.generate_content("Say 'OK' if you're working.")
        if response and response.text:
            print(f"✅ LLM service working: {response.text.strip()}")
            return True
    except Exception as e:
        print(f"❌ LLM service error: {str(e)}")
        return False
    
    return False

if __name__ == '__main__':
    print("="*80)
    print("🤖 LLM SERVICE TEST")
    print("="*80)
    print(f"Model: {LLM_MODEL}")
    print(f"API Key set: {'Yes' if GEMINI_API_KEY else 'No'}")
    print(f"Gemini available: {'Yes' if GEMINI_AVAILABLE else 'No'}")
    print()
    
    test_llm_connection()

