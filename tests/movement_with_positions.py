#!/usr/bin/env python

"""
MOVEMENT WITH SAVED POSITIONS

This script loads positions from positions.json and uses them for movement.
Run find_positions.py first to create the positions.json file!
"""

import json
import time
from pathlib import Path

from lerobot.robots.so101_follower.config_so101_follower import SO101FollowerConfig
from lerobot.robots.so101_follower.so101_follower import SO101Follower

# Config
robot_config = SO101FollowerConfig(
    port="/dev/tty.usbmodem5A7A0186421",
    id="follower",
    use_degrees=True,
)

robot = SO101Follower(robot_config)
robot.connect(calibrate=False)

# Load saved positions
positions_file = Path(__file__).parent / "positions.json"

if not positions_file.exists():
    print("❌ ERROR: positions.json not found!")
    print("Please run 'python tests/find_positions.py' first to record positions.")
    robot.disconnect()
    exit(1)

with open(positions_file, 'r') as f:
    positions = json.load(f)

print("\n" + "="*60)
print("  LOADED POSITIONS")
print("="*60)
for name in positions:
    print(f"  ✅ {name}")
print("="*60 + "\n")

# ========================================
# Example Movement Sequence
# ========================================

def pick_and_place(pickup_pos_name, delivery_pos_name):
    """
    Execute pick and place using saved positions.
    
    Args:
        pickup_pos_name: Name of pickup position in positions.json
        delivery_pos_name: Name of delivery position in positions.json
    """
    if pickup_pos_name not in positions:
        print(f"❌ Position '{pickup_pos_name}' not found!")
        return
    
    if delivery_pos_name not in positions:
        print(f"❌ Position '{delivery_pos_name}' not found!")
        return
    
    pickup_pos = positions[pickup_pos_name]
    delivery_pos = positions[delivery_pos_name]
    
    print(f"\n🤖 Starting pick and place:")
    print(f"   Pickup: {pickup_pos_name}")
    print(f"   Delivery: {delivery_pos_name}")
    
    # Go to home if it exists
    if "home" in positions:
        print("\n1️⃣ Moving to home...")
        robot.send_action(positions["home"])
        time.sleep(2)
    
    # Move to pickup position
    print(f"\n2️⃣ Moving to pickup position ({pickup_pos_name})...")
    pickup_open = {**pickup_pos, "gripper.pos": 0.0}  # Ensure gripper is open
    robot.send_action(pickup_open)
    time.sleep(2)
    
    # Close gripper
    print("\n3️⃣ Closing gripper (grasping)...")
    pickup_closed = {**pickup_pos, "gripper.pos": 80.0}
    robot.send_action(pickup_closed)
    time.sleep(1.5)
    
    # Lift slightly (reduce elbow angle by 10 degrees)
    print("\n4️⃣ Lifting object...")
    lift_pos = {**pickup_closed}
    lift_pos["elbow_flex.pos"] = pickup_closed["elbow_flex.pos"] - 10
    robot.send_action(lift_pos)
    time.sleep(1)
    
    # Move to delivery position
    print(f"\n5️⃣ Moving to delivery position ({delivery_pos_name})...")
    delivery_closed = {**delivery_pos, "gripper.pos": 80.0}
    robot.send_action(delivery_closed)
    time.sleep(3)
    
    # Release gripper
    print("\n6️⃣ Releasing object...")
    delivery_open = {**delivery_pos, "gripper.pos": 0.0}
    robot.send_action(delivery_open)
    time.sleep(1.5)
    
    # Return home
    if "home" in positions:
        print("\n7️⃣ Returning to home...")
        robot.send_action(positions["home"])
        time.sleep(2)
    
    print(f"\n✅ Pick and place complete!\n")


# ========================================
# Main Execution
# ========================================

try:
    # Example 1: Simple movement test
    if "home" in positions:
        print("Moving to home position...")
        robot.send_action(positions["home"])
        time.sleep(2)
    
    # Example 2: Test pickup position
    if "pickup" in positions:
        print("\nTesting pickup position...")
        robot.send_action(positions["pickup"])
        time.sleep(2)
    
    # Example 3: Full pick and place
    # Uncomment and modify based on your saved position names:
    # pick_and_place("pickup", "position_1")
    # time.sleep(2)
    # pick_and_place("pickup", "position_2")
    
    print("\n✅ Movement sequence complete!")

except KeyboardInterrupt:
    print("\n\n⚠️  Interrupted by user")
except Exception as e:
    print(f"\n\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    # Return to home before disconnecting
    if "home" in positions:
        print("\n🏠 Returning to home position...")
        robot.send_action(positions["home"])
        time.sleep(2)
    
    robot.disconnect()
    print("👋 Disconnected.")

