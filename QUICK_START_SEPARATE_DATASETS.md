# Quick Start: Separate Datasets for QR Medication Delivery

## Overview

Record **5 separate datasets** (30 episodes each) for QR code-based medication delivery to 5 different positions.

---

## Step 1: Record Position 1

```bash
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --robot.id=black \
    --dataset.repo_id=tpbailey/medication_position1 \
    --dataset.num_episodes=30 \
    --dataset.single_task="Deliver medication to Position 1" \
    --display_data=true \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue
```

✅ Record 30 episodes with target at Position 1

---

## Step 2: Record Positions 2-5

Repeat the command above, changing:
- `medication_position1` → `medication_position2`, `medication_position3`, etc.
- `"Position 1"` → `"Position 2"`, `"Position 3"`, etc.

See `RECORDING_COMMANDS.md` for all 5 commands.

---

## Step 3: Train Policies

Train a separate policy for each position:

```bash
# Position 1
lerobot-train \
    --policy.type=act \
    --dataset.repo_id=tpbailey/medication_position1 \
    --output_dir=outputs/medication_position1_policy

# Position 2
lerobot-train \
    --policy.type=act \
    --dataset.repo_id=tpbailey/medication_position2 \
    --output_dir=outputs/medication_position2_policy

# Repeat for positions 3, 4, 5
```

---

## Step 4: Generate QR Codes

```bash
cd tests

# Generate QR codes with position numbers
python generate_patient_qr.py
```

Or create custom ones:

```python
# QR code with position specified
{
  "patient": "John Smith",
  "medication": "Aspirin",
  "position": "1"
}
```

---

## Step 5: Run Delivery System

```bash
cd tests
python qr_medication_delivery.py
```

Edit the script first to:
1. Enable robot: `use_robot=True`
2. Set robot port
3. Load the 5 policies:

```python
system = MedicationDeliverySystem(use_robot=True)
system.setup_robot(robot_port="/dev/tty.usbmodem5A7A0186421")
system.load_policies({
    1: "outputs/medication_position1_policy",
    2: "outputs/medication_position2_policy",
    3: "outputs/medication_position3_policy",
    4: "outputs/medication_position4_policy",
    5: "outputs/medication_position5_policy",
})
```

---

## How It Works

1. **Scan QR code** → Extract patient name and position number
2. **Load policy** → Use policy for that specific position
3. **Execute delivery** → Robot delivers to that position
4. **Confirm** → Display patient name and position

---

## Code Example

```python
# When QR code is scanned
patient_info = {
    'patient': 'John Smith',
    'position': 1,  # Position from QR code
    'medication': 'Aspirin'
}

# Load the correct policy
position = patient_info['position']
policy = policies[position]  # policies[1]

# Execute delivery
policy.run(robot)
```

---

## File Structure

```
Hugging Face Hub:
  tpbailey/medication_position1  (30 episodes)
  tpbailey/medication_position2  (30 episodes)
  tpbailey/medication_position3  (30 episodes)
  tpbailey/medication_position4  (30 episodes)
  tpbailey/medication_position5  (30 episodes)

Local:
  outputs/medication_position1_policy/
  outputs/medication_position2_policy/
  outputs/medication_position3_policy/
  outputs/medication_position4_policy/
  outputs/medication_position5_policy/
```

---

## Benefits

✅ **Easy to call** - Just use position number: `policies[1]`, `policies[2]`, etc.
✅ **Independent** - Update one position without affecting others
✅ **Organized** - Clear separation of data
✅ **Debuggable** - Easy to identify which position has issues

---

## Next Steps

1. ✅ Mark 5 positions physically
2. ✅ Record Position 1 (30 episodes)
3. ✅ Record Position 2 (30 episodes)
4. ✅ Record Position 3 (30 episodes)
5. ✅ Record Position 4 (30 episodes)
6. ✅ Record Position 5 (30 episodes)
7. ✅ Train 5 policies
8. ✅ Generate QR codes
9. ✅ Test delivery system

---

## Complete Documentation

- **`RECORDING_COMMANDS.md`** - All 5 recording commands
- **`RECORDING_WORKFLOW.md`** - Detailed workflow guide
- **`JORDAN_EXAMPLE.md`** - Example commands
- **`PATIENT_QR_README.md`** - QR scanner documentation

Start recording Position 1 now! 🚀

