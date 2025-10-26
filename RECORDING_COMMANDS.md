lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --robot.id=black \
    --dataset.repo_id=tpbailey/test_run \
    --dataset.num_episodes=30 \
    --dataset.single_task="test run" \
    --display_data=true \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue



# Recording Commands - Separate Datasets Per Position

Record 5 separate datasets (30 episodes each) for better organization and easy integration with QR code system.

## Complete Motion Sequence

Each episode should include the **FULL** medication delivery sequence:

1. **Start** - Robot at home position, bottle at pickup location
2. **Approach** - Move to bottle
3. **Pickup** - Grasp bottle (close gripper)
4. **Lift** - Lift bottle safely
5. **Deliver** - Move to target position
6. **Place** - Place bottle at position
7. **Release** - Open gripper
8. **Return** - Return to home position

**Record this complete sequence for all 30 episodes per position!**

## Why Separate Datasets?

✅ **Better Organization** - Each position has its own dataset
✅ **Easy to Call** - Load specific position policy based on QR code
✅ **Independent Training** - Train each position separately
✅ **Easy Debugging** - Identify issues with specific positions
✅ **Flexible Updates** - Re-record one position without affecting others
✅ **Complete Motion** - Each policy learns pickup + delivery as one smooth motion

---

## Recording Commands

Using Hugging Face username: `tpbailey`

### Position 1 (30 episodes)

#--robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \


```bash



lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --display_data=follower \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=leader \
    --display_data=true \
    --dataset.repo_id=tpbailey/medication_replay_position3 \
    --dataset.num_episodes=1 \
    --dataset.single_task="Move Bottle to Position 3" \
    --dataset.episode_time_s=40 \
    --dataset.reset_time_s=10
```


lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.id=follower \
    --robot.cameras="{front: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=leader \
    --dataset.repo_id=tpbailey/medication_position1 \
    --dataset.num_episodes=10 \
    --dataset.single_task="Move Bottle to Position 1" \
    --display_data=true \

**Mark Position 1 location before recording!**

---

### Position 2 (30 episodes)

```bash
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --robot.id=black \
    --dataset.repo_id=tpbailey/medication_position2 \
    --dataset.num_episodes=30 \
    --dataset.single_task="Deliver medication to Position 2" \
    --display_data=true \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue
```

**Move target to Position 2 location before recording!**

---

### Position 3 (30 episodes)

```bash
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --robot.id=black \
    --dataset.repo_id=tpbailey/medication_position3 \
    --dataset.num_episodes=30 \
    --dataset.single_task="Deliver medication to Position 3" \
    --display_data=true \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue
```

**Move target to Position 3 location before recording!**

---

### Position 4 (30 episodes)

```bash
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --robot.id=black \
    --dataset.repo_id=tpbailey/medication_position4 \
    --dataset.num_episodes=30 \
    --dataset.single_task="Deliver medication to Position 4" \
    --display_data=true \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue
```

**Move target to Position 4 location before recording!**

---

### Position 5 (30 episodes)

```bash
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --robot.id=black \
    --dataset.repo_id=tpbailey/medication_position5 \
    --dataset.num_episodes=30 \
    --dataset.single_task="Deliver medication to Position 5" \
    --display_data=true \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue
```

**Move target to Position 5 location before recording!**

---

## Recording Checklist

### Before Starting

- [ ] Mark all 5 delivery positions with tape/labels
- [ ] Mark the **pickup location** (should be consistent for all episodes)
- [ ] Place bottle at pickup location
- [ ] Test teleoperation with both arms
- [ ] Verify camera can see pickup location AND all delivery positions
- [ ] Check USB connections
- [ ] Ensure adequate lighting
- [ ] Have medication bottles/containers ready
- [ ] Practice the complete motion: pickup → deliver → return

### Recording Setup

**Pickup Location:**
- Should be the **SAME** for all 5 positions
- Easily reachable by robot
- Clearly visible to camera
- Mark with tape so you can place bottle consistently

**Delivery Positions:**
- 5 different locations
- Well-separated from each other
- All within robot's reach
- Clearly marked with tape/labels

### For Each Position (30 Episodes)

**Per Episode:**
1. [ ] Place bottle at pickup location
2. [ ] Robot at home position
3. [ ] Start episode recording
4. [ ] **Pickup** - Approach and grasp bottle
5. [ ] **Deliver** - Move to target position X
6. [ ] **Place** - Set down bottle at position
7. [ ] **Return** - Go back to home position
8. [ ] End episode recording
9. [ ] Reset bottle to pickup location for next episode

**Progress:**
- [ ] Episodes 1-10 completed
- [ ] Episodes 11-20 completed
- [ ] Episodes 21-30 completed
- [ ] Verify all episodes saved successfully
- [ ] Take a break before next position

### Progress Tracker

- [ ] Position 1: 30 episodes recorded
- [ ] Position 2: 30 episodes recorded
- [ ] Position 3: 30 episodes recorded
- [ ] Position 4: 30 episodes recorded
- [ ] Position 5: 30 episodes recorded

**Total: 150 episodes across 5 datasets**

---

## Training Commands

After recording, train a policy for each position:

### Train Position 1 Policy

```bash
lerobot-train \
    --policy.type=act \
    --dataset.repo_id=tpbailey/medication_position1 \
    --output_dir=outputs/train/medication_position1_policy \
    --training.steps=10000 \
    --training.batch_size=32 \
    --training.num_workers=4 \
    --training.lr=1e-4 \
    --training.log_freq=100 \
    --training.save_freq=1000 \
    --wandb.enable=true \
    --wandb.project=medication_delivery \
    --wandb.run_name=position1_training \
    --policy.repo_id=tpbailey/medication_position1_policy \
    --job_name=medication_position1_job
```

lerobot-train \
  --dataset.repo_id=tpbailey/medication_position3 \
  --policy.type=act \
  --output_dir=outputs/train/medication_position3 \
  --job_name=medication_position3_job \
  --policy.device=mps \
  --wandb.enable=false \
  --policy.repo_id=$tpbailey/medication_position3_policy



lerobot-train \
  --dataset.repo_id=tpbailey/medication_position3 \
  --policy.type=act \
  --output_dir=outputs/train/medication_position3 \
  --job_name=medication_position3_job \
  --policy.device=mps \
  --wandb.enable=false \
  --policy.repo_id=$tpbailey/medication_position3_policy
youliangtan/so101-table-cleanup


### Train Position 2 Policy

```bash
lerobot-train \
    --policy.type=act \
    --dataset.repo_id=tpbailey/medication_position2 \
    --output_dir=outputs/medication_position2_policy \
    --training.num_epochs=1000 \
    --training.batch_size=8
```

### Train Position 3 Policy

```bash
lerobot-train \
    --policy.type=act \
    --dataset.repo_id=tpbailey/medication_position3 \
    --output_dir=outputs/medication_position3_policy \
    --training.num_epochs=1000 \
    --training.batch_size=8
```

### Train Position 4 Policy

```bash
lerobot-train \
    --policy.type=act \
    --dataset.repo_id=tpbailey/medication_position4 \
    --output_dir=outputs/medication_position4_policy \
    --training.num_epochs=1000 \
    --training.batch_size=8
```

### Train Position 5 Policy

```bash
lerobot-train \
    --policy.type=act \
    --dataset.repo_id=tpbailey/medication_position5 \
    --output_dir=outputs/medication_position5_policy \
    --training.num_epochs=1000 \
    --training.batch_size=8
```

---

## Using in Code

With separate datasets, you can easily load specific policies:

```python
from lerobot.policies import make_policy_from_checkpoint

# Load policies for each position
policies = {
    1: make_policy_from_checkpoint("outputs/medication_position1_policy"),
    2: make_policy_from_checkpoint("outputs/medication_position2_policy"),
    3: make_policy_from_checkpoint("outputs/medication_position3_policy"),
    4: make_policy_from_checkpoint("outputs/medication_position4_policy"),
    5: make_policy_from_checkpoint("outputs/medication_position5_policy"),
}

# When QR code is scanned, get position number
position = patient_info['position']  # e.g., 3

# Use the corresponding policy
policy = policies[position]
policy.run(robot)
```

---

## Dataset Organization

Your Hugging Face Hub will have:

```
tpbailey/
├── medication_position1/  (30 episodes)
├── medication_position2/  (30 episodes)
├── medication_position3/  (30 episodes)
├── medication_position4/  (30 episodes)
└── medication_position5/  (30 episodes)
```

Local outputs:

```
outputs/
├── medication_position1_policy/
├── medication_position2_policy/
├── medication_position3_policy/
├── medication_position4_policy/
└── medication_position5_policy/
```

---

## QR Code to Position Mapping

Create QR codes that specify the position:

### Option 1: Include Position in QR Code

```json
{"patient": "John Smith", "medication": "Aspirin", "position": "1"}
{"patient": "Jane Doe", "medication": "Metformin", "position": "2"}
{"patient": "Bob Johnson", "medication": "Lisinopril", "position": "3"}
{"patient": "Alice Williams", "medication": "Atorvastatin", "position": "4"}
{"patient": "Charlie Brown", "medication": "Ibuprofen", "position": "5"}
```

### Option 2: Map Patient to Position in Code

```python
# In your delivery system
position_map = {
    "John Smith": 1,
    "Jane Doe": 2,
    "Bob Johnson": 3,
    "Alice Williams": 4,
    "Charlie Brown": 5,
}

# When QR is scanned
patient = qr_data['patient']
position = position_map[patient]
policy = policies[position]
```

---

## Advantages of Separate Datasets

### 1. Easy Policy Selection

```python
# Simple and clear
if position == 1:
    policy = policies[1]
elif position == 2:
    policy = policies[2]
# etc.
```

### 2. Independent Updates

If Position 3 needs improvement:
- Re-record only Position 3 (30 episodes)
- Re-train only Position 3 policy
- Other positions unaffected

### 3. Performance Monitoring

Track success rate per position:

```python
success_rate = {
    1: 0.95,  # 95% success
    2: 0.92,  # 92% success
    3: 0.88,  # 88% success - needs improvement
    4: 0.94,  # 94% success
    5: 0.96,  # 96% success
}
```

### 4. Easy Debugging

If Position 3 fails:
- Check Position 3 dataset
- Review Position 3 episodes
- Re-train Position 3 policy
- No need to touch other positions

---

## Time Estimate

### Recording
- **Per position**: 30 episodes × 5-10 min = 2.5-5 hours
- **Total**: 5 positions × 3.75 hours = **~19 hours**
- **Recommended**: Spread over 5 days (1 position per day)

### Training
- **Per position**: 2-4 hours (depends on GPU)
- **Total**: 5 positions × 3 hours = **~15 hours**
- **Can run in parallel** if you have multiple GPUs

### Testing
- **Per position**: 30 minutes
- **Total**: **~2.5 hours**

---

## Quick Start Script

Save this as `record_all_positions.sh`:

```bash
#!/bin/bash

# Record all 5 positions
# Replace <my_username> with your Hugging Face username

USERNAME="<my_username>"
ROBOT_PORT="/dev/tty.usbmodem5A7A0186421"
TELEOP_PORT="/dev/tty.usbmodem5A7A0185961"

for i in {1..5}; do
    echo "=========================================="
    echo "Recording Position $i"
    echo "=========================================="
    echo "Move target to Position $i and press Enter..."
    read
    
    lerobot-record \
        --robot.type=so101_follower \
        --robot.port=$ROBOT_PORT \
        --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
        --robot.id=black \
        --dataset.repo_id=$USERNAME/medication_position$i \
        --dataset.num_episodes=30 \
        --dataset.single_task="Deliver medication to Position $i" \
        --display_data=true \
        --teleop.type=so101_leader \
        --teleop.port=$TELEOP_PORT \
        --teleop.id=blue
    
    echo "Position $i complete!"
    echo ""
done

echo "All positions recorded!"
```

Make it executable:
```bash
chmod +x record_all_positions.sh
./record_all_positions.sh
```

---

## Summary

✅ **5 separate datasets** (30 episodes each)
✅ **5 separate policies** (one per position)
✅ **Easy to call** in code based on QR code
✅ **Better organization** and debugging
✅ **Independent updates** per position

Start with Position 1 and work your way through! 🚀

