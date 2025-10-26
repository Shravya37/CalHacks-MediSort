#!/usr/bin/env python

"""
QR CODE MEDICATION DELIVERY - Using Replay Policies (NO TRAINING!)

This system uses recorded episodes as "policies" - no training required!
Just record one perfect demonstration per position, then call it from code.

Prerequisites:
1. Record 1 good episode for each position:
   - tpbailey/position1_recording (1 episode)
   - tpbailey/position2_recording (1 episode)
   - tpbailey/position3_recording (1 episode)
   - tpbailey/position4_recording (1 episode)
   - tpbailey/position5_recording (1 episode)
2. That's it! No training needed!
"""

import time

from lerobot.datasets.lerobot_dataset import LeRobotDataset
from lerobot.robots.so101_follower.config_so101_follower import SO101FollowerConfig
from lerobot.robots.so101_follower.so101_follower import SO101Follower
from lerobot.utils.constants import ACTION


class ReplayPolicy:
    """Replay policy - just plays back recorded episode."""
    
    def __init__(self, dataset_repo_id: str, episode_index: int = 0):
        self.dataset = LeRobotDataset(dataset_repo_id, episodes=[episode_index])
        episode_frames = self.dataset.hf_dataset.filter(
            lambda x: x["episode_index"] == episode_index
        )
        self.actions = episode_frames.select_columns(ACTION)
        self.num_frames = len(episode_frames)
        self.fps = self.dataset.fps
        self.current_step = 0
    
    def reset(self):
        self.current_step = 0
    
    def get_action(self) -> dict:
        if self.current_step >= self.num_frames:
            self.current_step = 0
        
        action_dict = {
            name: float(self.actions[self.current_step][ACTION][i])
            for i, name in enumerate(self.dataset.features[ACTION]["names"])
        }
        self.current_step += 1
        return action_dict


# ========================================
# Configuration
# ========================================

# Dataset recordings (one episode each - NO TRAINING!)
RECORDINGS = {
    1: "tpbailey/position1_recording",
    2: "tpbailey/position2_recording",
    3: "tpbailey/position3_recording",
    4: "tpbailey/position4_recording",
    5: "tpbailey/position5_recording",
}

robot_config = SO101FollowerConfig(
    port="/dev/tty.usbmodem5A7A0186421",
    id="follower",
    use_degrees=True,
)

# ========================================
# Mock QR Scanner
# ========================================

def scan_qr_code():
    """
    Mock QR code scanner. Replace with your actual implementation.
    
    Returns:
        dict: Patient info with position number
    """
    print("\n🔍 QR Code Scanner")
    position = int(input("Enter position number (1-5): "))
    
    return {
        "patient_name": f"Patient {position}",
        "medication": "Test Medication",
        "position": position,
    }

# ========================================
# Setup
# ========================================

print("\n🤖 Connecting to robot...")
robot = SO101Follower(robot_config)
robot.connect(calibrate=False)
print("✅ Robot connected!")

print("\n📦 Loading replay policies (NO TRAINING!)...")
policies = {}

for position_id, dataset_id in RECORDINGS.items():
    try:
        print(f"  Loading position {position_id} from {dataset_id}...")
        policies[position_id] = ReplayPolicy(dataset_id, episode_index=0)
        print(f"  ✅ Position {position_id} ready!")
    except Exception as e:
        print(f"  ⚠️  Could not load position {position_id}: {e}")

if not policies:
    print("\n❌ No policies loaded! Please record episodes first.")
    print("\nTo record an episode:")
    print("lerobot-record \\")
    print("    --robot.type=so101_follower \\")
    print("    --robot.port=/dev/tty.usbmodem5A7A0186421 \\")
    print("    --robot.id=follower \\")
    print("    --teleop.type=so101_leader \\")
    print("    --teleop.port=/dev/tty.usbmodem5A7A0185961 \\")
    print("    --teleop.id=leader \\")
    print("    --dataset.repo_id=tpbailey/position1_recording \\")
    print("    --dataset.num_episodes=1 \\")
    print("    --dataset.single_task='Deliver to Position 1' \\")
    print("    --dataset.video=false")
    robot.disconnect()
    exit(1)

print(f"\n✅ Loaded {len(policies)} replay policies!")

# ========================================
# Delivery Function
# ========================================

def deliver_medication(position_id: int) -> bool:
    """
    Execute medication delivery by replaying recorded episode.
    
    Args:
        position_id: Position number (1-5)
    
    Returns:
        bool: True if successful, False otherwise
    """
    if position_id not in policies:
        print(f"❌ No recording found for position {position_id}")
        return False
    
    print(f"\n🚀 Delivering to Position {position_id}...")
    
    policy = policies[position_id]
    policy.reset()
    
    try:
        for step in range(policy.num_frames):
            start_time = time.perf_counter()
            
            # Get next action from recording
            action = policy.get_action()
            
            # Send to robot
            robot.send_action(action)
            
            # Maintain FPS
            elapsed = time.perf_counter() - start_time
            time.sleep(max(0, (1.0 / policy.fps) - elapsed))
            
            # Progress
            if step % 50 == 0:
                progress = (step / policy.num_frames) * 100
                print(f"  Progress: {progress:.1f}%")
        
        print(f"✅ Delivery to Position {position_id} complete!")
        return True
        
    except Exception as e:
        print(f"❌ Error during delivery: {e}")
        return False

# ========================================
# Main Loop
# ========================================

print("\n" + "=" * 60)
print("  MEDICATION DELIVERY SYSTEM READY")
print("  Using Replay Policies (NO TRAINING!)")
print("=" * 60)
print("\nEach position will replay your recorded demonstration.")
print("No machine learning or training was needed!")
print("=" * 60)

try:
    while True:
        # Scan QR code
        qr_data = scan_qr_code()
        
        patient_name = qr_data["patient_name"]
        medication = qr_data["medication"]
        position = qr_data["position"]
        
        print("\n" + "-" * 60)
        print(f"  📋 Patient: {patient_name}")
        print(f"  💊 Medication: {medication}")
        print(f"  📍 Position: {position}")
        print("-" * 60)
        
        # Confirm
        confirm = input("\nProceed with delivery? (y/n): ").strip().lower()
        if confirm != 'y':
            print("⏭️  Delivery cancelled.\n")
            continue
        
        # Execute delivery (replay recorded episode)
        success = deliver_medication(position)
        
        if success:
            print(f"\n🎉 Successfully delivered to {patient_name}!")
        else:
            print(f"\n⚠️  Delivery failed. Please retry.")
        
        # Continue?
        another = input("\nScan another QR code? (y/n): ").strip().lower()
        if another != 'y':
            break

except KeyboardInterrupt:
    print("\n\n⚠️  System interrupted by user")
finally:
    robot.disconnect()
    print("\n👋 System shut down. Goodbye!")

