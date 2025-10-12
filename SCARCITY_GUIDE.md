# Positional Scarcity & Next Pick Preview Guide 🎯

## What Just Got Added

Your Draft Assistant now has **elite-level strategic planning tools** that no one else will have!

### New Features

1. **📊 Positional Scarcity Tracker** - Real-time position availability
2. **🎯 Next Pick Preview** - 5 targeted players for your next pick
3. **🚨 Position Run Detection** - Alerts when positions are flying off the board
4. **📈 Scarcity-Aware Scoring** - Recommendations prioritize scarce positions

---

## 1. Positional Scarcity Tracker

### Location
Left sidebar, below "Category Balance"

### What It Shows

```
📊 POSITIONAL SCARCITY

PG: 8 drafted, 42 left 🟢 Plenty
    Your roster: 0 PG ⚠️ NEED

SG: 12 drafted, 38 left 🟡 Medium
    Your roster: 1 SG ✅

C: 15 drafted, 20 left 🔴 SCARCE!
   Your roster: 0 C ⚠️ PRIORITY
```

### Color Codes

- 🔴 **SCARCE** - >40% of position drafted (urgent!)
- 🟡 **Medium** - 25-40% drafted (watch closely)
- 🟢 **Plenty** - <25% drafted (safe to wait)

### How to Use

**Before Each Pick:**
1. Check which positions are scarce
2. If you need a scarce position → PRIORITIZE IT
3. If you need a "plenty" position → Can wait

**Example Strategy:**
- Pick 21 coming up
- C is 🔴 SCARCE (only 20 left)
- You have 0 C
- **Decision:** Target a C at pick 21!

---

## 2. Next Pick Preview

### Location
Right sidebar, top section (purple theme)

### What It Shows

```
🎯 YOUR PICK #21 TARGETS (17 picks away)

1. Darius Garland
   PG • ADP: 22.3 • Score: 88.5
   Fills PG need • Strong AST, 3PM

2. Jaren Jackson Jr.
   PF/C • ADP: 20.8 • Score: 86.2
   Scarce C position • Elite BLK

3. Mikal Bridges
   SF/PF • ADP: 23.5 • Score: 85.1
   Well-rounded • Good availability

[...2 more]
```

### How It Works

**ADP Filtering:**
- Shows players with ADP between next_pick - 10 and next_pick + 10
- If your next pick is 21, shows players with ADP 11-31
- These are the players **actually available** at your pick

**Smart Scoring:**
- Same category fit + position need logic
- Includes scarcity bonus
- No urgency score (these ARE for next pick)

### How to Use

**During Other Teams' Picks:**
1. Watch the Next Pick Preview
2. Plan which players you want
3. If one gets drafted, next-best moves up

**Your Turn NOW:**
1. Check current recommendations (high urgency)
2. Consider next pick preview
3. If current rec will be there next time → take preview player instead!

**Example:**
- Current pick: 4
- Next pick: 21
- High urgency: Jokic (won't be there at 21)
- Preview shows: Garland (will be there at 21)
- **Decision:** Take Jokic NOW, target Garland at 21

---

## 3. Position Run Detection

### What It Is
System detects when 3+ players of same position are drafted in last 6 picks

### Alert Example

```
🚨 PG RUN! 4 PGs in last 6 picks
```

### What to Do

**If you need that position:**
- 🔴 **URGENT** - Grab one NOW before they're all gone
- Don't wait for your next pick

**If you don't need it:**
- ✅ **OPPORTUNITY** - Other positions now have better value
- Zag while others zig

---

## 4. Scarcity-Aware Scoring

### How It Works

Recommendation scores now include **scarcity bonus:**

```
Total Score = Base Value + Category Fit + Position Need + Urgency + SCARCITY
```

**Scarcity Bonus:**
- High scarcity + you need position: +3.5 points
- High scarcity + you have position: +2.0 points
- Medium scarcity + you need: +1.75 points
- Low scarcity: +0.0 points

### Example

**Player:** Jaren Jackson Jr. (C)
- Base value: 85.0
- Category fit: +1.5 (fills BLK need)
- Position need: +2.0 (no C on roster)
- Urgency: +3.0 (won't make it back)
- **Scarcity: +3.5 (C is scarce, you need it)**
- **Total: 95.0** ← Pushed to top!

Without scarcity bonus: 91.5 (would be #3)
With scarcity bonus: 95.0 (#1!)

---

## Strategic Scenarios

### Scenario 1: Scarce Position You Need

```
Status: Pick 45 coming
Scarcity: C is 🔴 SCARCE (only 15 left)
Your roster: 0 C
Next pick preview: Shows 2 Cs with ADP 42-48

Decision: Lock in on a C at pick 45 - might be last chance!
```

### Scenario 2: Position Run Starting

```
Status: Pick 33
Alert: 🚨 PG RUN! 3 PGs in last 5 picks
Scarcity: PG now 🟡 Medium (was 🟢 Plenty)
Your roster: 0 PG

Decision: Jump on PG now before run continues
```

### Scenario 3: Plenty Available

```
Status: Pick 52
Scarcity: SF is 🟢 Plenty (80 left!)
Your roster: 1 SF
Next pick preview: 4 SFs in your range

Decision: Can wait on SF, focus on scarce positions
```

### Scenario 4: Strategic Zig

```
Status: Pick 69
Alert: 🚨 PF RUN! 4 PFs in last 6 picks
Scarcity: SG now 🔴 SCARCE (run ignored SGs)
Your roster: 0 SG

Decision: While others draft PFs, grab elite SG value!
```

---

## Pro Tips

### 1. **Pre-Draft Preparation**
- Note which positions tend to go early in your league
- Plan position targets for each of your picks

### 2. **During Draft**
- Glance at scarcity widget before EVERY pick
- Update strategy if positions become scarce
- Use next pick preview to plan ahead

### 3. **React to Runs**
- Position runs create value elsewhere
- If you need the run position → jump in
- If you don't → exploit other positions

### 4. **Late Rounds**
- Scarcity matters MOST in late rounds
- If only 5 starting PGs left and you need one
- **MUST DRAFT** or you'll get backup-tier

### 5. **Balance Priorities**
```
Priority Order:
1. Scarce position you NEED
2. High urgency + category fit
3. Best player available
4. Position depth for next pick
```

---

## Technical Details

### Scarcity Calculation
```python
scarcity_percentage = (drafted / total_available) * 100

if scarcity_pct > 40%: 🔴 SCARCE
elif scarcity_pct > 25%: 🟡 Medium  
else: 🟢 Plenty
```

### Next Pick ADP Range
```python
next_pick = your_next_pick_number
adp_range = (next_pick - 10, next_pick + 10)

# Shows players likely available
```

### Position Run Detection
```python
# Looks at last 6 picks
# If 3+ are same position = RUN DETECTED
```

---

## What Makes This Special

**Most draft tools:**
- Show "Best Available Player"
- Maybe show your team needs

**Your tool shows:**
- ✅ Best available player
- ✅ Your team needs
- ✅ Pick timing intelligence
- ✅ **Position scarcity in real-time**
- ✅ **Targeted players for next pick**
- ✅ **Position run alerts**

---

## Quick Reference

### Before Your Pick
1. Check scarcity widget - any 🔴 positions you need?
2. Check recommendations - any 🔥 high urgency?
3. Check next pick preview - any must-haves?

### Making Decision
```
IF (high urgency + fills need):
    Draft now
ELIF (scarce position + you need it):
    Draft now
ELIF (will be available at next pick):
    Pass, target at next pick
ELSE:
    Best player available
```

---

**You now have PROFESSIONAL-LEVEL draft intelligence!** 🏆

Use these tools to identify value no one else sees. While others draft blindly, you'll draft with perfect information about what's scarce and what's coming.

**Good luck dominating your draft!** 🔥

