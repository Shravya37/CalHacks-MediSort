#!/usr/bin/env python3
"""
Test a single ReplayPolicy to verify recordings work
"""
from tests.replay_policy import ReplayPolicy
from lerobot.robots.so101_follower.config_so101_follower import SO101FollowerConfig
from lerobot.robots.so101_follower.so101_follower import SO101Follower

# ========================================
# Configuration
# ========================================

# Which position to test (1-5)
TEST_POSITION = 1

# Dataset for this position
DATASET_REPO_ID = f"tpbailey/medication_replay_position{TEST_POSITION}"

robot_config = SO101FollowerConfig(
    port="/dev/tty.usbmodem5A7A0186421",
    id="follower",
    use_degrees=True,
)

# ========================================
# Main
# ========================================

print("\n" + "=" * 60)
print(f"  TESTING REPLAY POLICY - POSITION {TEST_POSITION}")
print("=" * 60)

# Load the replay policy
print(f"\n📦 Loading replay policy from {DATASET_REPO_ID}...")
try:
    policy = ReplayPolicy(DATASET_REPO_ID, episode_index=0)
    print(f"✅ Policy loaded! {policy.num_frames} frames, {policy.num_frames/policy.fps:.1f}s duration")
except Exception as e:
    print(f"❌ Failed to load policy: {e}")
    exit(1)

# Connect to robot
print("\n🤖 Connecting to robot...")
robot = SO101Follower(robot_config)
robot.connect(calibrate=False)
print("✅ Robot connected!")

# Ready to execute
print("\n" + "=" * 60)
print("  READY TO REPLAY")
print("=" * 60)
print(f"Position: {TEST_POSITION}")
print(f"Duration: {policy.num_frames/policy.fps:.1f} seconds")
print(f"Frames: {policy.num_frames}")
print("=" * 60)

input("\n⚠️  Make sure robot has clear path! Press ENTER to start (Ctrl+C to cancel)...")

try:
    # Execute the policy
    policy.execute(robot, loop=False)
    print("\n✅ Replay successful!")
    
except KeyboardInterrupt:
    print("\n⚠️  Cancelled by user")
except Exception as e:
    print(f"\n❌ Error during replay: {e}")
    import traceback
    traceback.print_exc()
finally:
    robot.disconnect()
    print("\n👋 Disconnected.")

