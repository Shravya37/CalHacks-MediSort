#!/usr/bin/env python

"""
QR Code Medication Delivery System
Scans patient QR codes and delivers medication to the corresponding position using trained policy.
"""

import time

import torch

from lerobot.datasets.lerobot_dataset import LeRobotDataset
from lerobot.policies.factory import make_policy, make_pre_post_processors
from lerobot.robots.so101_follower.config_so101_follower import SO101FollowerConfig
from lerobot.robots.so101_follower.so101_follower import SO101Follower
from lerobot.utils.constants import OBS_STR
from lerobot.utils.utils import get_safe_torch_device

# config

# Paths to trained policies (one per position)
POLICY_PATHS = {
    1: "outputs/train/position1_policy",
    2: "outputs/train/position2_policy",
    3: "outputs/train/position3_policy",
    4: "outputs/train/position4_policy",
    5: "outputs/train/position5_policy",
}

# Corresponding datasets
DATASET_REPOS = {
    1: "tpbailey/medication_position1",
    2: "tpbailey/medication_position2",
    3: "tpbailey/medication_position3",
    4: "tpbailey/medication_position4",
    5: "tpbailey/medication_position5",
}

robot_config = SO101FollowerConfig(
    port="/dev/tty.usbmodem5A7A0186421",
    id="follower",
    use_degrees=True,
)

# ========================================
# Mock QR Scanner (Replace with real one)
# ========================================

def scan_qr_code():
    """
    Mock QR code scanner. Replace this with your actual QR scanning code.
    
    Returns:
        dict: Patient information including position number
    """
    # In real system, this would scan QR code and decode it
    # For now, just ask user
    print("\n🔍 QR Code Scanner (Mock)")
    position = int(input("Enter position number (1-5): "))
    
    return {
        "patient_name": f"Patient {position}",
        "medication": "Test Medication",
        "position": position
    }

# ========================================
# Load Robot
# ========================================

print("\n🤖 Connecting to robot...")
robot = SO101Follower(robot_config)
robot.connect(calibrate=False)
print("✅ Robot connected!")

device = get_safe_torch_device("cuda", log=True)

# ========================================
# Load All Policies
# ========================================

print("\n🧠 Loading all policies...")
policies = {}
preprocessors = {}
postprocessors = {}
datasets = {}

for position_id in POLICY_PATHS:
    print(f"\n  Loading policy for position {position_id}...")
    
    # Load dataset
    datasets[position_id] = LeRobotDataset(DATASET_REPOS[position_id])
    
    # Load policy
    policies[position_id] = make_policy(
        policy_path=POLICY_PATHS[position_id],
        ds_meta=datasets[position_id].meta,
    )
    policies[position_id].to(device)
    policies[position_id].eval()
    
    # Load processors
    preprocessors[position_id], postprocessors[position_id] = make_pre_post_processors(
        policy_path=POLICY_PATHS[position_id],
        dataset_stats=datasets[position_id].meta.stats,
    )
    
    print(f"  ✅ Position {position_id} policy loaded!")

print("\n✅ All policies loaded and ready!")

# ========================================
# Delivery Function
# ========================================

def deliver_medication(position_id: int):
    """
    Execute medication delivery to specified position using trained policy.
    
    Args:
        position_id: Position number (1-5)
    """
    if position_id not in policies:
        print(f"❌ No policy trained for position {position_id}")
        return False
    
    print(f"\n🚀 Delivering to Position {position_id}...")
    
    # Get the right policy, dataset, and processors
    policy = policies[position_id]
    dataset = datasets[position_id]
    preprocessor = preprocessors[position_id]
    postprocessor = postprocessors[position_id]
    
    # Reset policy
    policy.reset()
    
    try:
        max_steps = 300  # Adjust based on task length
        
        for step in range(max_steps):
            start_time = time.perf_counter()
            
            # Get observation
            obs = robot.get_observation()
            
            # Convert to policy format
            observation_dict = {}
            for key, value in obs.items():
                if key.endswith(".pos"):
                    observation_dict[f"{OBS_STR}.{key}"] = torch.tensor([value], device=device)
                elif "." in key and not key.endswith(".pos"):
                    observation_dict[f"{OBS_STR}.{key}"] = torch.tensor(
                        value, device=device
                    ).unsqueeze(0)
            
            # Preprocess, predict, postprocess
            processed_obs = preprocessor(observation_dict)
            
            with torch.no_grad():
                policy_output = policy.select_action(processed_obs)
            
            processed_action = postprocessor(policy_output)
            
            # Convert to robot action
            action_dict = {}
            for i, name in enumerate(dataset.features["action"]["names"]):
                action_dict[name] = float(processed_action[0, i].cpu().numpy())
            
            # Send to robot
            robot.send_action(action_dict)
            
            # Maintain FPS
            elapsed = time.perf_counter() - start_time
            time.sleep(max(0, (1.0 / dataset.fps) - elapsed))
            
            if step % 50 == 0:
                print(f"  Progress: {step}/{max_steps}")
        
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
print("=" * 60)
print("\nSystem is ready to scan QR codes and deliver medication!")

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
        
        # Confirm before delivery
        confirm = input("\nProceed with delivery? (y/n): ").strip().lower()
        if confirm != 'y':
            print("⏭️  Delivery cancelled.\n")
            continue
        
        # Execute delivery
        success = deliver_medication(position)
        
        if success:
            print(f"\n🎉 Successfully delivered to {patient_name}!")
        else:
            print(f"\n⚠️  Delivery failed. Please retry.")
        
        # Continue or exit
        another = input("\nScan another QR code? (y/n): ").strip().lower()
        if another != 'y':
            break

except KeyboardInterrupt:
    print("\n\n⚠️  System interrupted by user")
finally:
    robot.disconnect()
    print("\n👋 System shut down. Goodbye!")
