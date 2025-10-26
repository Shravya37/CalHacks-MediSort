# Robot Control Approaches - Which One Should You Use?

There are **4 different ways** to control your SO101 robot. Here's when to use each one:

---

## 📊 Quick Comparison

| Approach | Setup Time | Adaptability | Code Complexity | Callable in Code? | Best For |
|----------|-----------|--------------|-----------------|-------------------|----------|
| **1. Replay (Command)** | Minutes | ❌ None | ⭐ Very Simple | ❌ No | Testing recordings |
| **2. Replay Policy** | Minutes | ❌ None | ⭐⭐ Simple | ✅ Yes! | Fixed tasks, quick deploy |
| **3. Hardcoded Positions** | Hours | ❌ Low | ⭐⭐ Simple | ✅ Yes | Manual control, prototypes |
| **4. Trained Policy** | Days | ✅ High | ⭐⭐⭐ Medium | ✅ Yes | Production, adaptability |
| **5. Hybrid** | Days | ⭐ Medium | ⭐⭐ Simple | ✅ Yes | Best of both worlds |

---

## 1️⃣ Replay Episodes (NO Policy)

### What It Is:
Plays back exact recorded movements. **Does NOT create a callable policy!**

### When to Use:
- ✅ Test if your recording worked
- ✅ Demo to someone what you recorded
- ✅ Fixed, repeated task (like a robot factory)

### Limitations:
- ❌ NOT callable from code (just replays)
- ❌ Must be EXACTLY same setup every time
- ❌ If anything moves, robot will fail
- ❌ No adaptability at all

### How to Use:

**Command:**
```bash
lerobot-replay \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.id=follower \
    --dataset.repo_id=tpbailey/medication_position1 \
    --episode=0
```

**Script:** `tests/replay_episode.py`

---

## 2️⃣ Replay Policy (Callable, NO Training!) ⭐ WHAT YOU ASKED FOR

### What It Is:
A "policy" that replays a recorded episode, but **callable from your code** like a real policy. **NO TRAINING REQUIRED!**

### When to Use:
- ✅ **Want to call from code** (like a policy)
- ✅ Fixed, repeatable task
- ✅ One perfect demonstration per position
- ✅ Need fast deployment (no training time)
- ✅ Integrate with QR code system

### Advantages:
- ✅ **Callable from code** (what you wanted!)
- ✅ No training time (minutes vs hours)
- ✅ Simple to understand
- ✅ Works with QR scanning
- ✅ One good demo is enough

### Limitations:
- ❌ Not adaptive (same motion every time)
- ❌ Fails if setup changes
- ❌ Not robust to variations

### How to Use:

**Step 1: Record ONE good episode per position**
```bash
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.id=follower \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=leader \
    --dataset.repo_id=tpbailey/position1_recording \
    --dataset.num_episodes=1 \
    --dataset.single_task="Deliver to Position 1" \
    --dataset.video=false
```

**Step 2: Use in code (NO TRAINING!)**
```python
from replay_policy import ReplayPolicy

# Load replay policy (NO TRAINING!)
policy = ReplayPolicy("tpbailey/position1_recording", episode_index=0)

# Use it!
policy.reset()
action = policy.get_action()
robot.send_action(action)

# Or execute entire episode
policy.execute(robot)
```

**Scripts:**
- `tests/replay_policy.py` - Single replay policy
- `tests/qr_replay_delivery.py` - QR code + replay policies system

---

## 3️⃣ Hardcoded Positions (Pure Algorithm)

### What It Is:
You manually teach robot where to go, save positions, call them in code.

### When to Use:
- ✅ Quick prototyping
- ✅ Fixed environment (bottle always in same spot)
- ✅ Demo or proof-of-concept
- ✅ Don't want to train ML models

### Limitations:
- ❌ Not robust (fails if anything moves slightly)
- ❌ Need to manually find all positions
- ❌ Brittle to environmental changes

### How to Use:

**Step 1: Find positions**
```bash
python tests/find_positions.py
```

**Step 2: Use positions**
```bash
python tests/movement_with_positions.py
```

**In your code:**
```python
import json
from lerobot.robots.so101_follower import SO101Follower

# Load positions
with open("positions.json") as f:
    positions = json.load(f)

# Move to position
robot.send_action(positions["pickup"])
robot.send_action(positions["position_1"])
```

**Scripts:** 
- `tests/find_positions.py` - Teach positions
- `tests/movement_with_positions.py` - Use positions
- `tests/movement.py` - Simple movement test

---

## 4️⃣ Trained Policy (Imitation Learning) ✨ FOR ROBUSTNESS

### What It Is:
Record 30+ demos, train a neural network (ACT policy), get a callable policy you can use in code.

### When to Use:
- ✅ Production medication delivery system
- ✅ Need robustness (bottle position varies slightly)
- ✅ Want adaptability
- ✅ Need to call from QR code system

### Advantages:
- ✅ **Callable from code** (what you want!)
- ✅ Robust to small variations
- ✅ Learns from demonstrations
- ✅ Can integrate with QR scanning

### How to Use:

**Step 1: Record 30 episodes per position**
```bash
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.id=follower \
    --robot.cameras="{front: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 15}}" \
    --dataset.fps=15 \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=leader \
    --dataset.repo_id=tpbailey/medication_position1 \
    --dataset.num_episodes=30 \
    --dataset.single_task="Deliver to Position 1" \
    --dataset.video=false
```

**Step 2: Train policy (1-3 hours)**
```bash
lerobot-train \
    --policy.type=act \
    --dataset.repo_id=tpbailey/medication_position1 \
    --output_dir=outputs/train/position1_policy \
    --training.steps=10000 \
    --training.batch_size=32 \
    --wandb.enable=true \
    --wandb.project=medication_delivery
```

**Step 3: Use in code**
```python
from lerobot.policies.factory import make_policy

# Load trained policy
policy = make_policy(policy_path="outputs/train/position1_policy")

# Use it!
action = policy.select_action(observation)
robot.send_action(action)
```

**Scripts:**
- `tests/use_trained_policy.py` - Use single policy
- `tests/qr_medication_delivery.py` - QR code + multiple policies

---

## 4️⃣ Hybrid Approach (Best of Both Worlds)

### What It Is:
Use hardcoded positions for navigation, trained policy for manipulation.

### Example:
```python
# Use hardcoded navigation to get near bottle
robot.send_action(positions["approach_pickup"])

# Use trained policy for precise grasping
policy.execute(task="grasp bottle")

# Use hardcoded navigation to delivery area
robot.send_action(positions["position_1"])

# Use trained policy for precise placement
policy.execute(task="place bottle")
```

---

## 🎯 Recommendation for Your Medication Delivery System

### **Option A: Quick Deploy (This Week)** ⭐ RECOMMENDED
Use **Replay Policies** (Approach #2)
- Record 1 perfect demo per position (5 episodes total)
- Callable from code
- Works with QR scanning
- NO TRAINING NEEDED!

Files: `replay_policy.py`, `qr_replay_delivery.py`

### **Option B: More Robust (1-2 Weeks)**
Use **Trained Policies** (Approach #4)
- Record 30 episodes per position (5 positions = 150 total episodes)
- Train 5 policies (one per position)
- More adaptive and robust
- Handles variations better

Files: `use_trained_policy.py`, `qr_medication_delivery.py`

### **Option C: Hybrid (Best of Both)**
Use **Replay Policies** for initial deployment, then upgrade:
1. Week 1: Deploy with replay policies
2. Week 2-3: Collect more data during use
3. Week 4: Train ACT policies with all data
4. Week 5: Upgrade to trained policies

---

## 📋 Summary Table

| Question | Answer |
|----------|--------|
| **Does command-line replay create a policy?** | ❌ No, just playback |
| **Can I call replay from code?** | ✅ YES! Use `ReplayPolicy` class |
| **Need 1 episode, no training?** | ✅ Use `ReplayPolicy` (what you wanted!) |
| **How to get adaptive policy?** | Train with `lerobot-train` (30+ episodes) |
| **Fastest way to deploy?** | Replay policy (1 episode, no training) |
| **Most robust solution?** | Trained policy (ACT) |
| **What for quick demo?** | Replay policy + QR scanning |
| **What for production?** | Start with replay, upgrade to trained |

---

## 🔄 The Complete Workflow

```
┌─────────────────────────────────────────┐
│  PHASE 1: PROTOTYPE (Hours)              │
│                                          │
│  1. Run find_positions.py                │
│     → Save pickup and delivery positions │
│                                          │
│  2. Run movement_with_positions.py       │
│     → Test hardcoded movements           │
│                                          │
│  3. Demo to stakeholders ✅              │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  PHASE 2: PRODUCTION (1-2 Weeks)         │
│                                          │
│  1. Record 30 episodes per position      │
│     → lerobot-record                     │
│                                          │
│  2. Train 5 policies                     │
│     → lerobot-train (1-3 hrs each)       │
│                                          │
│  3. Integrate with QR scanning           │
│     → qr_medication_delivery.py          │
│                                          │
│  4. Deploy production system ✅          │
└─────────────────────────────────────────┘
```

---

## 🎓 Learning Path

**Week 1:** Understand replay vs hardcoded vs trained policy
- Try `replay_episode.py`
- Try `find_positions.py` and `movement_with_positions.py`
- Understand the differences

**Week 2:** Build hardcoded prototype
- Record all 5 positions
- Build basic pick-and-place
- Demo to stakeholders

**Week 3:** Record training data
- Record 30 episodes for position 1
- Record 30 episodes for position 2
- (etc.)

**Week 4:** Train policies
- Train 5 policies (can do in parallel)
- Test each policy
- Integrate with QR scanning

**Week 5:** Production deployment
- Full QR code integration
- Error handling
- Final testing

---

## 💡 Key Takeaways

1. **Replay ≠ Policy** - Replay just plays back, doesn't create callable code
2. **For callable policy** - Must train with `lerobot-train`
3. **Start simple** - Use hardcoded positions first
4. **Then upgrade** - Train policies for robustness
5. **Production system** - Trained policies + QR scanning

---

Need help? Check the individual README files:
- `POSITIONS_README.md` - Hardcoded positions guide
- `APPROACHES_COMPARISON.md` - This file

**Questions?** Ask in Discord or open an issue!

