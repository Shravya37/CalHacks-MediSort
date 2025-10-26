# Recording Workflow: 5 Positions × 30 Episodes Each

This guide explains how to record 150 episodes (30 per position) for QR code-controlled robot positioning.

## Overview

- **Total Episodes**: 150
- **Positions**: 5 different positions
- **Episodes per Position**: 30
- **Goal**: Train robot to go to specific positions based on QR code scans

## Recording Strategy

### Option 1: Record All Positions in One Session (Recommended)

Record all 150 episodes in a single recording session:

```bash
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --robot.id=black \
    --dataset.repo_id=tpbailey/medication_delivery_5positions \
    --dataset.num_episodes=150 \
    --dataset.single_task="Deliver medication to position" \
    --display_data=true \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue
```

**During recording:**
1. Episodes 1-30: Position 1
2. Episodes 31-60: Position 2
3. Episodes 61-90: Position 3
4. Episodes 91-120: Position 4
5. Episodes 121-150: Position 5

Keep a log of which episodes correspond to which position.

---

### Option 2: Record Each Position Separately (Better Organization)

Record 5 separate datasets, one for each position:

#### Position 1
```bash
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --robot.id=black \
    --dataset.repo_id=tpbailey/medication_position1 \
    --dataset.num_episodes=30 \
    --dataset.single_task="Deliver to Position 1" \
    --display_data=true \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue
```

#### Position 2
```bash
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --robot.id=black \
    --dataset.repo_id=tpbailey/medication_position2 \
    --dataset.num_episodes=30 \
    --dataset.single_task="Deliver to Position 2" \
    --display_data=true \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue
```

#### Position 3
```bash
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --robot.id=black \
    --dataset.repo_id=tpbailey/medication_position3 \
    --dataset.num_episodes=30 \
    --dataset.single_task="Deliver to Position 3" \
    --display_data=true \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue
```

#### Position 4
```bash
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --robot.id=black \
    --dataset.repo_id=tpbailey/medication_position4 \
    --dataset.num_episodes=30 \
    --dataset.single_task="Deliver to Position 4" \
    --display_data=true \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue
```

#### Position 5
```bash
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --robot.id=black \
    --dataset.repo_id=tpbailey/medication_position5 \
    --dataset.num_episodes=30 \
    --dataset.single_task="Deliver to Position 5" \
    --display_data=true \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue
```

---

## Recording Tips

### Before Recording

1. **Mark the 5 positions** physically (tape on table/floor)
2. **Label positions**: Position 1, 2, 3, 4, 5
3. **Test teleop** to ensure smooth control
4. **Check camera view** - all positions should be visible
5. **Prepare medication containers** or objects for each position

### During Recording

1. **Be consistent** - same motion pattern for each position
2. **Vary slightly** - small variations help the model generalize
3. **Complete motion** - start from home, deliver, return to home
4. **Take breaks** - record 10 episodes, rest, continue

### Recording Checklist (per position)

- [ ] Position medication/object at target location
- [ ] Start recording command
- [ ] Record 30 episodes:
  - [ ] Episodes 1-10
  - [ ] Episodes 11-20
  - [ ] Episodes 21-30
- [ ] Verify all episodes saved
- [ ] Move to next position

---

## QR Code Integration

After recording and training, you'll map QR codes to positions:

### QR Code Mapping

Create QR codes with JSON data:

```json
{"patient": "John Smith", "position": "1"}
{"patient": "Jane Doe", "position": "2"}
{"patient": "Bob Johnson", "position": "3"}
{"patient": "Alice Williams", "position": "4"}
{"patient": "Charlie Brown", "position": "5"}
```

### Integration Script

After training, use this workflow:

1. **Scan QR code** → Extract patient name and position
2. **Load corresponding policy** → Based on position number
3. **Execute delivery** → Robot goes to that position
4. **Confirm delivery** → Display patient name

---

## Training After Recording

### Option 1: Train One Policy Per Position

Train 5 separate policies:

```bash
# Train Position 1 policy
lerobot-train \
    --policy.type=act \
    --dataset.repo_id=tpbailey/medication_position1 \
    --output_dir=outputs/position1_policy

# Train Position 2 policy
lerobot-train \
    --policy.type=act \
    --dataset.repo_id=tpbailey/medication_position2 \
    --output_dir=outputs/position2_policy

# ... repeat for positions 3, 4, 5
```

### Option 2: Train One Multi-Position Policy

Combine all datasets and train one policy:

```bash
lerobot-train \
    --policy.type=act \
    --dataset.repo_id=tpbailey/medication_delivery_5positions \
    --output_dir=outputs/multi_position_policy
```

Then use conditioning or task specification to select position.

---

## Complete Workflow Example

### Step 1: Record Data

```bash
# Record all 150 episodes (30 per position)
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --robot.id=black \
    --dataset.repo_id=tpbailey/medication_delivery_5positions \
    --dataset.num_episodes=150 \
    --dataset.single_task="Deliver medication to position" \
    --display_data=true \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue
```

**Keep a log:**
```
Episodes 1-30:    Position 1 (Front Left)
Episodes 31-60:   Position 2 (Front Right)
Episodes 61-90:   Position 3 (Center)
Episodes 91-120:  Position 4 (Back Left)
Episodes 121-150: Position 5 (Back Right)
```

### Step 2: Train Policy

```bash
lerobot-train \
    --policy.type=act \
    --dataset.repo_id=tpbailey/medication_delivery_5positions \
    --output_dir=outputs/medication_policy \
    --training.num_epochs=1000
```

### Step 3: Generate QR Codes

```bash
cd tests
python generate_patient_qr.py "John Smith" "Aspirin" "100mg" "08:00"
python generate_patient_qr.py "Jane Doe" "Metformin" "500mg" "12:00"
# ... etc for each patient/position
```

### Step 4: Create Delivery System

Integrate QR scanner with robot control (see next section).

---

## Estimated Time

- **Recording**: ~5-10 minutes per episode
  - 150 episodes × 7.5 min average = **18-20 hours total**
  - Spread over multiple days recommended
  
- **Training**: 2-8 hours depending on GPU

- **Testing**: 1-2 hours

---

## File Organization

```
lerobot/
├── datasets/
│   ├── medication_position1/  (30 episodes)
│   ├── medication_position2/  (30 episodes)
│   ├── medication_position3/  (30 episodes)
│   ├── medication_position4/  (30 episodes)
│   └── medication_position5/  (30 episodes)
├── outputs/
│   ├── position1_policy/
│   ├── position2_policy/
│   ├── position3_policy/
│   ├── position4_policy/
│   └── position5_policy/
└── patient_qr_codes/
    ├── patient_position1.png
    ├── patient_position2.png
    ├── patient_position3.png
    ├── patient_position4.png
    └── patient_position5.png
```

---

## Next Steps

1. ✅ Set up recording environment (mark positions)
2. ✅ Test teleoperation
3. ✅ Record 30 episodes for Position 1
4. ✅ Record 30 episodes for Position 2
5. ✅ Record 30 episodes for Position 3
6. ✅ Record 30 episodes for Position 4
7. ✅ Record 30 episodes for Position 5
8. ✅ Train policy/policies
9. ✅ Generate QR codes
10. ✅ Integrate QR scanner with trained policy
11. ✅ Test complete system

---

## Tips for Success

### Recording Quality
- **Smooth motions** - avoid jerky movements
- **Consistent speed** - similar timing for each episode
- **Complete trajectories** - always return to home position
- **Good lighting** - ensure camera can see clearly

### Position Design
- **Well-separated** - positions should be distinct
- **Reachable** - within robot's workspace
- **Safe** - no collisions or obstacles
- **Visible** - camera can see all positions

### Data Quality
- **Variety** - slight variations in approach angle
- **Consistency** - same general motion pattern
- **Success rate** - aim for >90% successful episodes
- **Check recordings** - review episodes periodically

---

## Troubleshooting

### If recording fails
- Check USB connections
- Verify robot ports with `lerobot-find-port`
- Test camera with `lerobot-find-cameras`
- Ensure enough disk space

### If episodes are inconsistent
- Practice teleoperation first
- Slow down movements
- Mark exact positions clearly
- Use visual guides

### If training doesn't converge
- Check data quality
- Increase number of episodes
- Adjust learning rate
- Try different policy types

---

## Ready to Start?

Run this command to begin recording:

```bash
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --robot.id=black \
    --dataset.repo_id=tpbailey/medication_delivery_5positions \
    --dataset.num_episodes=150 \
    --dataset.single_task="Deliver medication to position" \
    --display_data=true \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue
```

**Remember**: Episodes 1-30 = Position 1, 31-60 = Position 2, etc.

Good luck with your recording! 🎥🤖

