# Quick Start Guide - Draft in 30 Minutes! ⏰

## What's New? 🎉

✅ **Fixed Setup Teams Button** - Modal now opens properly  
✅ **Injury Status** - All players show injury badges  
✅ **AI Insights** - Top 10 recommendations have Gemini-powered analysis (optional)
✅ **PICK TIMING INTELLIGENCE** - 🔥 NEW! Knows your exact pick schedule & urgency!

## Start Your Draft NOW

### Option 1: Without AI (Fastest - 2 minutes)
```bash
python3 api_server.py
```
Then open `frontend/index.html` in your browser.

### Option 2: With AI Insights (5 minutes setup)

1. **Get API Key** (2 min): https://makersuite.google.com/app/apikey

2. **Create .env file**:
   ```bash
   cp env.example .env
   ```

3. **Edit .env** and add your key:
   ```
   GEMINI_API_KEY=your_key_here
   LLM_MODEL=gemini-1.5-flash
   ```

4. **Start server**:
   ```bash
   python3 api_server.py
   ```

5. **Open frontend**: `frontend/index.html` in browser

## Draft Workflow

1. **Setup Teams** (if 12-team league):
   - Click "⚙️ Setup Teams" button
   - Enter all 12 team names in draft order
   - Click "Save Teams & Start Draft"

2. **Draft Your Players**:
   - Top recommendations auto-update based on your needs
   - Injury status shown with colored badges
   - AI insights (if enabled) explain why each player fits
   - Click "Draft" or select team from dropdown

3. **Track Category Balance**:
   - Left panel shows your team's strengths/weaknesses
   - Recommendations prioritize filling gaps

4. **NEW: Watch Pick Urgency** 🔥:
   - **🔥 DRAFT NOW** = Won't be there at your next pick
   - **⚠️ Consider** = Might not make it back
   - **✅ Can Wait** = Safe to pass
   - Header shows: "Your next: 21 (1 away)"

## Troubleshooting

**Setup Teams button not working?**
→ Hard refresh (Cmd+Shift+R) to get CSS updates

**No AI insights?**
→ That's OK! System works great without AI. Add key later if you want.

**Injury badges not showing?**
→ Click "🏥 Update Injuries" button to refresh from ESPN

---

**Good luck with your draft! 🏀**

