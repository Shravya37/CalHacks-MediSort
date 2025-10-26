# Position Teaching & Movement System

This folder contains scripts to **teach your robot where to pick things up** and then execute movements using those saved positions.

## 📁 Files

1. **`find_positions.py`** - Record positions by moving robot manually
2. **`movement_with_positions.py`** - Execute movements using saved positions
3. **`positions.json`** - Auto-generated file containing all saved positions
4. **`movement.py`** - Simple movement test (your current script)
5. **`calibrate.py`** - One-time calibration script

---

## 🚀 Quick Start - 3 Steps

### Step 1: Find and Save Positions

Run the position finder script:

```bash
python tests/find_positions.py
```

**What it does:**
1. Disables robot torque (you can move it by hand)
2. You manually move the robot to each position
3. Press ENTER to save each position
4. Saves all positions to `positions.json`

**Example workflow:**

```
Move robot to position and press ENTER (or type 'done'): [ENTER]
Enter name for this position: home
✅ Saved position 'home'

Move robot to position and press ENTER (or type 'done'): [ENTER]
Enter name for this position: pickup
✅ Saved position 'pickup'

Move robot to position and press ENTER (or type 'done'): [ENTER]
Enter name for this position: position_1
✅ Saved position 'position_1'

Move robot to position and press ENTER (or type 'done'): done
✅ Saved 3 positions to: positions.json
```

**Recommended positions to save:**
- `home` - Rest/safe position
- `pickup` - Where bottles are placed
- `position_1` - First delivery location (patient 1)
- `position_2` - Second delivery location (patient 2)
- `position_3` - Third delivery location (patient 3)
- (etc.)

---

### Step 2: View Saved Positions

Check what was saved:

```bash
cat tests/positions.json
```

Example output:
```json
{
  "home": {
    "shoulder_pan.pos": 0.0,
    "shoulder_lift.pos": 0.0,
    "elbow_flex.pos": 0.0,
    "wrist_flex.pos": 0.0,
    "wrist_roll.pos": 0.0,
    "gripper.pos": 0.0
  },
  "pickup": {
    "shoulder_pan.pos": 30.5,
    "shoulder_lift.pos": -45.2,
    "elbow_flex.pos": 60.8,
    "wrist_flex.pos": 20.1,
    "wrist_roll.pos": 0.0,
    "gripper.pos": 0.0
  }
}
```

---

### Step 3: Use Saved Positions

Run the movement script:

```bash
python tests/movement_with_positions.py
```

**What it does:**
1. Loads positions from `positions.json`
2. Executes movements using those positions
3. Can do full pick-and-place sequences

---

## 📝 Example Use Cases

### Use Case 1: Medication Delivery

**Setup positions:**
```bash
python tests/find_positions.py
```

Save these positions:
- `home` - Safe rest position
- `pickup` - Where medication bottles are placed
- `patient_1` - Bed 1 delivery location
- `patient_2` - Bed 2 delivery location
- `patient_3` - Bed 3 delivery location
- `patient_4` - Bed 4 delivery location
- `patient_5` - Bed 5 delivery location

**Then modify `movement_with_positions.py`:**

```python
# At the end of the file, add:

# Deliver medication to all patients
pick_and_place("pickup", "patient_1")
time.sleep(2)

pick_and_place("pickup", "patient_2")
time.sleep(2)

pick_and_place("pickup", "patient_3")
time.sleep(2)

# etc.
```

---

### Use Case 2: QR Code-Based Delivery

Create a new script that scans QR codes and uses saved positions:

```python
import json
from pathlib import Path
from lerobot.robots.so101_follower import SO101Follower, SO101FollowerConfig

# Load positions
with open("tests/positions.json") as f:
    positions = json.load(f)

# Setup robot
robot_config = SO101FollowerConfig(
    port="/dev/tty.usbmodem5A7A0186421",
    id="follower",
    use_degrees=True,
)
robot = SO101Follower(robot_config)
robot.connect(calibrate=False)

# Scan QR code (your QR scanning function)
qr_data = scan_qr_code()  # Returns {"patient": "John", "position": 1}
position_id = qr_data["position"]

# Deliver to that position
position_name = f"patient_{position_id}"
if position_name in positions:
    pick_and_place(robot, "pickup", position_name)
else:
    print(f"Position {position_name} not found!")

robot.disconnect()
```

---

## 🔧 Modifying Saved Positions

### Edit Manually

```bash
nano tests/positions.json
# or
code tests/positions.json  # VS Code
```

### Re-record Specific Position

1. Load current positions
2. Record new position
3. Update that specific entry

```python
import json

# Load existing positions
with open("tests/positions.json") as f:
    positions = json.load(f)

# Update specific position (after moving robot there)
positions["pickup"] = {
    "shoulder_pan.pos": 35.0,  # New values
    "shoulder_lift.pos": -50.0,
    # ... etc
}

# Save back
with open("tests/positions.json", "w") as f:
    json.dump(positions, f, indent=2)
```

---

## 🎯 Tips for Teaching Positions

### 1. Always Save a Home Position First
- Safe, middle-of-range position
- Use as starting/ending point for all movements
- Prevents crashes when switching positions

### 2. Test Each Position Individually
After saving positions, test them one by one:

```python
robot.send_action(positions["pickup"])
time.sleep(2)
# Does it look right? If not, re-record it!
```

### 3. Account for Gripper State
When teaching:
- **Pickup positions**: Gripper should be open (0.0)
- **Delivery positions**: Can be open or closed

The scripts automatically adjust gripper during execution.

### 4. Add Intermediate Positions
For safer movement:

```
home -> approach_pickup -> pickup -> lift -> travel -> approach_delivery -> delivery -> home
```

### 5. Test with Object First
Place the actual object (bottle) at pickup location when teaching to ensure accurate positioning.

---

## 🐛 Troubleshooting

### "positions.json not found"
**Solution:** Run `python tests/find_positions.py` first!

### Robot doesn't move smoothly
**Solution:** Add more intermediate positions between pickup and delivery.

### Robot crashes into things
**Solution:** 
- Save a "safe travel height" position
- Always go through safe height between positions
- Add this to your script:
```python
robot.send_action(positions["safe_height"])
time.sleep(1)
```

### Gripper doesn't grip properly
**Solution:** Adjust gripper value (0-100):
- 0 = Fully open
- 50 = Half closed
- 80 = Mostly closed (good for most objects)
- 100 = Fully closed (might be too tight)

Test different values:
```python
test_grip = {**positions["pickup"], "gripper.pos": 70.0}
robot.send_action(test_grip)
```

### Position slightly off each time
**Solution:** This is normal! For perfect positioning, you'd need:
- Imitation learning (ACT policy)
- Computer vision feedback
- Force sensors

---

## 📊 Workflow Summary

```
┌─────────────────────────────────────────┐
│  1. find_positions.py                    │
│     - Move robot by hand                 │
│     - Press ENTER to save positions      │
│     - Creates positions.json             │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  2. positions.json                       │
│     - Contains all saved positions       │
│     - Can edit manually if needed        │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  3. movement_with_positions.py           │
│     - Loads positions from JSON          │
│     - Executes pick-and-place            │
│     - Can integrate QR scanning          │
└─────────────────────────────────────────┘
```

---

## ✨ Next Steps

After you're comfortable with this system:

1. **Add computer vision** to detect bottle positions dynamically
2. **Integrate QR code scanning** for automatic position selection
3. **Add error handling** (retry logic, safety checks)
4. **Consider imitation learning** (ACT) for more robust, adaptive behavior

But for now, this hardcoded position system should work great for your medication delivery demo! 🚀

---

**Questions?** Check the main README or open an issue!

