#!/usr/bin/env python

"""
REPLAY A RECORDED EPISODE

This script replays a single episode from a recorded dataset.
No training or machine learning needed - just playback!
"""

import time

from lerobot.datasets.lerobot_dataset import LeRobotDataset
from lerobot.robots.so101_follower.config_so101_follower import SO101FollowerConfig
from lerobot.robots.so101_follower.so101_follower import SO101Follower
from lerobot.utils.constants import ACTION

# ========================================
# Configuration
# ========================================

DATASET_REPO_ID = "tpbailey/medication_replay_position3"  # Your dataset name
EPISODE_INDEX = 0  # Which episode to replay (0 = first episode)

robot_config = SO101FollowerConfig(
    port="/dev/tty.usbmodem5A7A0186421",
    id="follower",
    use_degrees=True,
)

# ========================================
# Load Dataset and Robot
# ========================================

print(f"\n📦 Loading dataset: {DATASET_REPO_ID}")
print(f"🎬 Episode to replay: {EPISODE_INDEX}")

# Load the specific episode
dataset = LeRobotDataset(DATASET_REPO_ID, episodes=[EPISODE_INDEX])

# Filter to only get frames from this episode
episode_frames = dataset.hf_dataset.filter(lambda x: x["episode_index"] == EPISODE_INDEX)
actions = episode_frames.select_columns(ACTION)

print(f"✅ Loaded {len(episode_frames)} frames from episode {EPISODE_INDEX}")
print(f"⏱️  Duration: {len(episode_frames) / dataset.fps:.1f} seconds at {dataset.fps} fps\n")

# Connect to robot
print("🤖 Connecting to robot...")
robot = SO101Follower(robot_config)
robot.connect(calibrate=False)
print("✅ Robot connected!\n")

# ========================================
# Replay Episode
# ========================================

print("=" * 60)
print(f"  REPLAYING EPISODE {EPISODE_INDEX}")
print("=" * 60)
print("⚠️  The robot will now move. Make sure the area is clear!")
print("=" * 60)

input("Press ENTER to start replay (Ctrl+C to cancel)...")

try:
    for idx in range(len(episode_frames)):
        start_time = time.perf_counter()
        
        # Get recorded action from dataset
        action_dict = {
            name: float(actions[idx][ACTION][i]) 
            for i, name in enumerate(dataset.features[ACTION]["names"])
        }
        
        # Send action to robot
        robot.send_action(action_dict)
        
        # Wait to maintain correct fps
        elapsed = time.perf_counter() - start_time
        sleep_time = max(0, (1.0 / dataset.fps) - elapsed)
        time.sleep(sleep_time)
        
        # Progress indicator
        if idx % 10 == 0:
            progress = (idx / len(episode_frames)) * 100
            print(f"Progress: {progress:.1f}% ({idx}/{len(episode_frames)} frames)")
    
    print("\n" + "=" * 60)
    print("  ✅ REPLAY COMPLETE!")
    print("=" * 60)

except KeyboardInterrupt:
    print("\n\n⚠️  Replay interrupted by user")
except Exception as e:
    print(f"\n\n❌ Error during replay: {e}")
    import traceback
    traceback.print_exc()
finally:
    robot.disconnect()
    print("\n👋 Robot disconnected.")

