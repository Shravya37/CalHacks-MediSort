#!/usr/bin/env python

"""
USE A TRAINED POLICY IN YOUR CODE

This script shows how to load a trained policy and use it to control the robot.
This is what you want if you need to call policies from your QR code system!

Prerequisites:
1. Record 30+ episodes
2. Train a policy using lerobot-train
3. Have the trained policy in outputs/ folder or on HuggingFace Hub
"""

import time

import torch

from lerobot.datasets.lerobot_dataset import LeRobotDataset
from lerobot.policies.factory import make_policy, make_pre_post_processors
from lerobot.robots.so101_follower.config_so101_follower import SO101FollowerConfig
from lerobot.robots.so101_follower.so101_follower import SO101Follower
from lerobot.utils.constants import OBS_STR
from lerobot.utils.utils import get_safe_torch_device

# ========================================
# Configuration
# ========================================

# Path to your trained policy
POLICY_PATH = "outputs/train/position1_policy"  # Local path
# OR use HuggingFace hub path:
# POLICY_PATH = "tpbailey/position1_policy"

# Dataset used for training (needed for stats/normalization)
DATASET_REPO_ID = "tpbailey/medication_position1"

# Robot configuration
robot_config = SO101FollowerConfig(
    port="/dev/tty.usbmodem5A7A0186421",
    id="follower",
    use_degrees=True,
)

# ========================================
# Load Policy and Robot
# ========================================

print("\n🤖 Loading robot...")
robot = SO101Follower(robot_config)
robot.connect(calibrate=False)
print("✅ Robot connected!")

print("\n📦 Loading dataset metadata...")
dataset = LeRobotDataset(DATASET_REPO_ID)
print("✅ Dataset loaded!")

print("\n🧠 Loading trained policy...")
device = get_safe_torch_device("cuda", log=True)

# Load the policy
policy = make_policy(
    policy_path=POLICY_PATH,
    ds_meta=dataset.meta,
)
policy.to(device)
policy.eval()
print("✅ Policy loaded!")

# Load preprocessor and postprocessor
print("\n⚙️  Loading processors...")
preprocessor, postprocessor = make_pre_post_processors(
    policy_path=POLICY_PATH,
    dataset_stats=dataset.meta.stats,
)
print("✅ Processors loaded!")

# ========================================
# Run Policy
# ========================================

print("\n" + "=" * 60)
print("  RUNNING TRAINED POLICY")
print("=" * 60)
print("⚠️  The robot will now move. Make sure the area is clear!")
print("=" * 60)

input("\nPress ENTER to start (Ctrl+C to cancel)...")

try:
    # Reset policy state
    policy.reset()
    
    # Run for N steps (or until task is complete)
    max_steps = 300  # Adjust based on your task length
    
    for step in range(max_steps):
        start_time = time.perf_counter()
        
        # Get current observation from robot
        obs = robot.get_observation()
        
        # Convert observation to policy format
        observation_dict = {}
        for key, value in obs.items():
            if key.endswith(".pos"):
                observation_dict[f"{OBS_STR}.{key}"] = torch.tensor([value], device=device)
            elif "." in key and not key.endswith(".pos"):
                # Camera images
                observation_dict[f"{OBS_STR}.{key}"] = torch.tensor(
                    value, device=device
                ).unsqueeze(0)
        
        # Add task if your policy uses it
        # observation_dict["task"] = "Deliver medication to Position 1"
        
        # Preprocess observation
        processed_obs = preprocessor(observation_dict)
        
        # Get action from policy
        with torch.no_grad():
            policy_output = policy.select_action(processed_obs)
        
        # Postprocess action
        processed_action = postprocessor(policy_output)
        
        # Convert to robot action format
        action_dict = {}
        for i, name in enumerate(dataset.features["action"]["names"]):
            action_dict[name] = float(processed_action[0, i].cpu().numpy())
        
        # Send action to robot
        robot.send_action(action_dict)
        
        # Maintain control frequency
        elapsed = time.perf_counter() - start_time
        sleep_time = max(0, (1.0 / dataset.fps) - elapsed)
        time.sleep(sleep_time)
        
        # Progress indicator
        if step % 50 == 0:
            print(f"Step {step}/{max_steps}")
    
    print("\n" + "=" * 60)
    print("  ✅ POLICY EXECUTION COMPLETE!")
    print("=" * 60)

except KeyboardInterrupt:
    print("\n\n⚠️  Interrupted by user")
except Exception as e:
    print(f"\n\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    robot.disconnect()
    print("\n👋 Robot disconnected.")

