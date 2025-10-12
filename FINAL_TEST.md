# Final Pre-Draft Test Checklist ✅

## Quick 2-Minute Test Before Your Draft

### 1. Start API Server
```bash
python3 api_server.py
```

**Expected Output**:
```
🏀 FANTASY BASKETBALL DRAFT ASSISTANT API
✅ Loaded 500+ players
✅ Loaded team state
⚠️  GEMINI_API_KEY not set in environment  (this is OK!)
📡 Starting Flask server on http://localhost:5001
```

### 2. Open Frontend
- Open `frontend/index.html` in Chrome/Firefox
- You should see:
  - Purple gradient header
  - Empty "My Team" panel on left
  - Player recommendations in middle
  - "Recent Picks" on right

### 3. Test Setup Teams Button
- Click "⚙️ Setup Teams" button
- **Should**: Modal pops up with 12 team input fields
- **If not**: Hard refresh browser (Cmd+Shift+R or Ctrl+Shift+R)

### 4. Check Injury Badges
- Look at player recommendations
- Players with injuries show colored badges:
  - 🔴 Out
  - 🟡 Day-to-Day (DTD)
  - 🟠 Questionable

### 5. Test Draft Function
- Click "Draft" on any player
- Player should appear in "My Team" panel on left
- Category balance should update below team

### 6. Optional: Test AI (if you set up API key)
- Top 10 recommendations should show:
  - Gray text (rule-based reason)
  - Purple box with 🤖 (AI insight)
- If no API key: Only gray text shows (this is fine!)

---

## Troubleshooting

**API won't start?**
```bash
# Check if port 5001 is in use
lsof -ti:5001 | xargs kill -9
python3 api_server.py
```

**Modal still not opening?**
1. Hard refresh: Cmd+Shift+R (Mac) or Ctrl+Shift+R (Windows)
2. Check browser console (F12) for errors
3. Make sure you're opening `frontend/index.html` (not just index.html)

**No recommendations showing?**
- Check API server is running
- Check `players_database.json` exists and has data
- Open browser console (F12) and check for errors

**AI insights not showing?**
- This is optional! System works great without AI
- If you want AI: Follow instructions in `SETUP_LLM.md`

---

## You're Ready! 🎉

If all above tests pass, you're 100% ready for your draft.

**Commands to remember during draft**:
- Restart API: `Ctrl+C` then `python3 api_server.py`
- Refresh injuries: Click "🏥 Update Injuries" button in UI
- Hard refresh browser: `Cmd+Shift+R` or `Ctrl+Shift+R`

**Good luck! 🏀**

