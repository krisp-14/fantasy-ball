# 🏀 START HERE - Your Draft is Ready!

## Quick Start (30 seconds)

```bash
cd /Users/KrisPathmanathan/Desktop/fantasy-ball
python3 api_server.py
```

Then **open** `frontend/index.html` in your browser.

---

## What Makes Your Tool Special? 🎯

### 1. **Pick Timing Intelligence**
Your assistant knows you're **Position 4 in a snake draft** and has your exact picks:
- Picks: 4, 21, 33, 45, 52, 69, 76, 93, 100, 117, 124, 141, 148

**It tells you:**
- 🔥 **HIGH URGENCY** - "This player won't make it back to you - DRAFT NOW!"
- ⚠️ **MEDIUM** - "Might not make it - consider strongly"
- ✅ **LOW** - "Safe to wait - will be available later"

### 2. **Positional Scarcity Tracker** (NEW!)
**Real-time position availability monitoring**
- Shows drafted vs available for each position
- Color-coded: 🔴 SCARCE, 🟡 Medium, 🟢 Plenty
- Alerts when positions running out
- Detects position runs (3+ in 6 picks)

### 3. **Next Pick Preview** (NEW!)
**Top 5 targets specifically for your NEXT pick**
- Filtered by ADP range around your next pick
- Plan ahead across multiple picks
- Updates in real-time
- Purple-themed section in right sidebar

### 4. **Smart Recommendations**
Considers:
- Player value
- Your team's category needs
- Position requirements
- Draft timing urgency
- **Positional scarcity** ← NEW!

### 5. **Real-Time Injury Tracking**
- 🔴 Out
- 🟡 Day-to-Day
- 🟠 Questionable
- Auto-updates from ESPN

### 6. **AI Insights** (Optional)
Top 10 players get Gemini-powered analysis explaining WHY to draft them.

---

## Your Draft Workflow

### Before Draft Starts:

1. **Setup Teams** (Optional but recommended):
   - Click "⚙️ Setup Teams" button
   - Enter all 12 team names in draft order
   - You're position 4: "Kris"

2. **Add AI** (Optional - 5 min):
   - See `SETUP_LLM.md` for instructions
   - Get API key from: https://makersuite.google.com/app/apikey
   - Create `.env` file with key

### During Draft:

1. **Watch the Header:**
   ```
   Overall Pick: 20 • Your next: 21 (1 away) • 🔥 YOUR PICK NOW!
   ```

2. **Look for Urgency Badges:**
   - 🔥 **DRAFT NOW** badges = Priority picks
   - Cards with pulsing borders = Won't be available later
   - ADP shows if player is falling/rising

3. **Draft Players:**
   - Your team: Click "Draft" button
   - Other teams: Select team from dropdown
   - Pick number auto-increments

4. **Monitor Category Balance:**
   - Left panel shows strengths/weaknesses
   - 💪💪 Very Strong
   - 💪 Strong  
   - ➖ Average
   - ⚠️ Weak
   - 🚨 Very Weak

---

## Example Scenario

**Pick 3 just happened, your turn (Pick 4):**

```
🏀 Top Recommendations:

1. 🔥 Nikola Jokic - HIGH URGENCY
   ADP: 2.0 | Score: 95.5 | Next Pick: 3 away
   🤖 AI: "Elite across-the-board contributor. Best player 
   available and fills immediate need for rebounds and assists."
   
2. 🔥 Luka Doncic - HIGH URGENCY  
   ADP: 3.5 | Score: 94.8 | Next Pick: 3 away
   🤖 AI: "Triple-double threat who will anchor your assists 
   and points. Won't last to pick 21."

3. ⚠️ Joel Embiid - MEDIUM URGENCY
   ADP: 5.2 | Score: 93.2 | Next Pick: 3 away
   🤖 AI: "Might slip to 21 but risky. Dominant in points, 
   rebounds, blocks. Consider health."
```

**Decision:** Take Jokic or Luka NOW (HIGH urgency). Embiid MIGHT make it back but risky.

---

## Key Features

### Header Info
- **Overall Pick** - Current draft pick number
- **Your next** - Shows "21 (1 away)" or "🔥 YOUR PICK NOW!"
- **Team Size** - Players drafted out of 13

### Player Cards Show
- **Urgency Badge** - 🔥/⚠️/✅ priority indicator
- **ADP** - Average Draft Position
- **Score** - Total recommendation score
- **Rank** - Adjusted rank considering your needs
- **Next Pick** - "3 away" = picks until your turn
- **AI Insight** - Natural language explanation (if enabled)
- **Injury Badge** - Real-time injury status

### Category Balance
- **Visual indicators** - Color-coded strength levels
- **Z-scores** - Statistical strength per category
- **Auto-updates** - Changes as you draft

---

## Pro Tips

### Urgency Strategy:
1. **High urgency (🔥)** - Draft even if not perfect fit
2. **Multiple high urgency** - Sort by total score
3. **Low urgency (✅)** - Be picky, you have time
4. **Late value (❌)** - Injury comeback or underrated

### Draft Strategy:
1. **First 3 rounds** - Take best available
2. **Rounds 4-7** - Fill weak categories
3. **Rounds 8+** - Upside + depth
4. **Monitor opponents** - Track their category builds

### Category Strategy:
- **Punt 1-2 categories** - Can't win them all
- **Target complementary players** - FG% + FT% rare
- **Balance counting stats** - Don't ignore any category
- **Stream TO** - Can fix with smart pickups

---

## Documentation

- **QUICK_START.md** - Fast start guide
- **DRAFT_TIMING_GUIDE.md** - Complete timing system explanation
- **SETUP_LLM.md** - AI setup instructions
- **FINAL_UPDATES.md** - What's new
- **CHANGES_SUMMARY.md** - Technical details

---

## Troubleshooting

**API won't start?**
```bash
lsof -ti:5001 | xargs kill -9  # Kill any process on port
python3 api_server.py
```

**Frontend not loading?**
- Make sure API is running first
- Hard refresh: Cmd+Shift+R (Mac) or Ctrl+Shift+R (Windows)
- Check browser console (F12) for errors

**No urgency badges?**
- System needs `team_tracker.json` with draft config
- Check that file has `draft_config` section
- Restart API server

**Recommendations seem off?**
- Click "🏥 Update Injuries" to refresh injury data
- Check category balance - might be targeting weak areas
- Urgency system prioritizes timing over raw value

---

## What You're About to Do

You're going to dominate your draft with:
✅ Real-time injury data
✅ Smart category-based recommendations  
✅ Position need tracking
✅ **DRAFT TIMING INTELLIGENCE**
✅ AI-powered insights (optional)

Most people just wing it with a cheat sheet. You have a **real-time draft advisor** that knows:
- Your exact pick schedule
- Your team's needs
- Who will/won't be available
- Statistical fit for each player

---

## Good Luck! 🏆

**Open terminal. Start server. Open browser. Draft.**

You've got this! 🔥

