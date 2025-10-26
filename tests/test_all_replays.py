#!/usr/bin/env python3
"""
Test all 5 ReplayPolicies - manually select which position to deliver
"""
from tests.replay_policy import ReplayPolicy
from lerobot.robots.so101_follower.config_so101_follower import SO101FollowerConfig
from lerobot.robots.so101_follower.so101_follower import SO101Follower

# ========================================
# Configuration
# ========================================

DATASETS = {
    1: "tpbailey/medication_replay_position1",
    2: "tpbailey/medication_replay_position2",
    3: "tpbailey/medication_replay_position3",
}

robot_config = SO101FollowerConfig(
    port="/dev/tty.usbmodem5A7A0186421",
    id="follower",
    use_degrees=True,
)

# ========================================
# Main
# ========================================

print("\n" + "=" * 60)
print("  MEDICATION DELIVERY - ALL POSITIONS")
print("=" * 60)

# Load all policies
print("\n📦 Loading all replay policies...")
policies = {}

for position, dataset_id in DATASETS.items():
    try:
        policy = ReplayPolicy(dataset_id, episode_index=0)
        policies[position] = policy
        print(f"  ✅ Position {position}: {policy.num_frames} frames ({policy.num_frames/policy.fps:.1f}s)")
    except Exception as e:
        print(f"  ❌ Position {position}: {e}")

if not policies:
    print("\n❌ No policies loaded! Check your recordings.")
    exit(1)

print(f"\n✅ Loaded {len(policies)} positions!")

# Connect to robot
print("\n🤖 Connecting to robot...")
robot = SO101Follower(robot_config)
robot.connect(calibrate=False)
print("✅ Robot connected!")

# Main loop
print("\n" + "=" * 60)
print("  MANUAL DELIVERY SYSTEM")
print("=" * 60)
print("Available positions:", list(policies.keys()))
print("Type position number (1-3) or 'q' to quit")
print("=" * 60)

try:
    while True:
        # Get user input
        user_input = input("\n📍 Enter position (1-3) or 'q': ").strip().lower()
        
        if user_input == 'q':
            print("Exiting...")
            break
        
        try:
            position = int(user_input)
        except ValueError:
            print("❌ Invalid input. Enter 1-3 or 'q'")
            continue
        
        if position not in policies:
            print(f"❌ Position {position} not available!")
            print(f"Available positions: {list(policies.keys())}")
            continue
        
        # Deliver
        print(f"\n🚀 Delivering to position {position}...")
        try:
            policies[position].execute(robot, loop=False)
            print(f"✅ Delivery to position {position} complete!")
        except Exception as e:
            print(f"❌ Error during delivery: {e}")
        
except KeyboardInterrupt:
    print("\n⚠️  Interrupted by user")
finally:
    robot.disconnect()
    print("\n👋 Disconnected.")

