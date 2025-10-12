# Draft Timing Intelligence Guide 🎯

## What's New?

Your Draft Assistant now **knows your exact pick schedule** and uses it to give you **intelligent urgency recommendations**!

## Your Pick Schedule (Snake Draft, Position 4)

**Round 1-13 Picks:**
- Pick 4 (Round 1)
- Pick 21 (Round 2 - snake back)
- Pick 33 (Round 3)
- Pick 45 (Round 4)
- Pick 52 (Round 5)
- Pick 69 (Round 6)
- Pick 76 (Round 7)
- Pick 93 (Round 8)
- Pick 100 (Round 9)
- Pick 117 (Round 10)
- Pick 124 (Round 11)
- Pick 141 (Round 12)
- Pick 148 (Round 13)

## How It Works

### Urgency Levels

The system compares each player's **ADP (Average Draft Position)** to your **next pick** to determine urgency:

#### 🔥 HIGH URGENCY - "DRAFT NOW"
- Player's ADP falls between current pick and your next pick
- **These players will likely be gone if you wait**
- Top priority - strong recommendation to draft now
- Card has pulsing red border

#### ⚠️ MEDIUM URGENCY - "Consider"
- Player's ADP is within 12 picks after your next pick
- Might not make it back to you
- Good value if they fit your needs

#### ✅ LOW URGENCY - "Can Wait"
- Player's ADP is well after your next pick
- Should still be available next time
- Safe to pass if you have higher priorities

#### ❌ LATE VALUE - "Likely Gone"
- Player's ADP was before the current pick
- Usually means they're falling in the draft
- Could be great value (injury comeback, underrated, etc.)

### Smart Scoring

The recommendation score now includes:
1. **Base Value** - Player's overall fantasy value
2. **Category Fit** - How well they fill your team needs
3. **Position Need** - Roster construction bonus
4. **Urgency Bonus** - NEW! Timing-based adjustment
   - High urgency: +3.0 points
   - Medium urgency: +1.5 points
   - Low urgency: +0.0 points

This means a HIGH URGENCY player gets pushed up in your recommendations!

## Header Info

The header now shows:
- **Overall Pick:** Current pick number in the draft
- **Your next:** Your next pick and how many picks until then
- **🔥 YOUR PICK NOW!** - Appears when it's your turn

## Auto-Tracking

✅ **Automatic:** When you draft a player, the overall pick increments automatically
✅ **Automatic:** When you mark someone else's pick, the overall pick increments
✅ **Manual:** You can also manually update the current pick if needed

## Example Scenario

**Current Pick: 20**
**Your Next Pick: 21 (1 away)**

**Recommendations:**
1. 🔥 **Tyrese Haliburton** - ADP: 20.5 - HIGH URGENCY "DRAFT NOW"
   - Someone might snipe him right before you!
   
2. ⚠️ **Mikal Bridges** - ADP: 28.3 - MEDIUM URGENCY "Consider"
   - Might not make it back to pick 33
   
3. ✅ **Dejounte Murray** - ADP: 45.8 - LOW URGENCY "Can Wait"
   - Should be available at your next pick (33)

## Tips

1. **Trust the urgency badges** - They're based on real ADP data
2. **High urgency players** - Draft them even if not perfect fit
3. **Multiple high urgency** - Sort by overall recommendation score
4. **Don't overthink low urgency** - You'll get another crack at them
5. **Track other teams' needs** - Use the team setup feature

## API Endpoint

If you need to manually update the current pick:

```bash
curl -X POST http://localhost:5001/api/update-current-pick \
  -H "Content-Type: application/json" \
  -d '{"current_pick": 25}'
```

## Future Enhancements

Potential additions:
- Scarcity analysis (position runs)
- Opponent team tracking
- Value vs. need decision matrix
- Historical draft trend analysis

---

**This system gives you a HUGE advantage!** You'll know exactly when to pull the trigger on players. 🎯

