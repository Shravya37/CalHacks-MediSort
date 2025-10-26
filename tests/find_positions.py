#!/usr/bin/env python

"""
POSITION FINDER SCRIPT

This script helps you find and save positions for your robot.

Usage:
1. Run this script
2. Manually move the robot to desired positions
3. Press ENTER to record each position
4. Positions are saved to positions.json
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

print("\n" + "="*60)
print("  POSITION FINDER - Find and Save Robot Positions")
print("="*60)
print("\nInstructions:")
print("1. Manually move the robot to each desired position")
print("2. Press ENTER to record that position")
print("3. Give each position a name (e.g., 'pickup', 'position_1')")
print("4. Type 'done' when finished")
print("="*60 + "\n")

# Disable torque so you can move the robot manually
print("⚠️  Disabling torque - you can now move the robot by hand")
robot.bus.disable_torque()

saved_positions = {}

while True:
    # Wait for user input
    user_input = input("\nMove robot to position and press ENTER (or type 'done'): ").strip()
    
    if user_input.lower() == 'done':
        break
    
    # Get position name
    position_name = input("Enter name for this position (e.g., 'pickup', 'position_1'): ").strip()
    
    if not position_name:
        print("❌ Position name cannot be empty. Try again.")
        continue
    
    # Read current position
    obs = robot.get_observation()
    
    # Extract joint positions
    current_position = {
        "shoulder_pan.pos": float(obs["shoulder_pan.pos"]),
        "shoulder_lift.pos": float(obs["shoulder_lift.pos"]),
        "elbow_flex.pos": float(obs["elbow_flex.pos"]),
        "wrist_flex.pos": float(obs["wrist_flex.pos"]),
        "wrist_roll.pos": float(obs["wrist_roll.pos"]),
        "gripper.pos": float(obs["gripper.pos"]),
    }
    
    # Save position
    saved_positions[position_name] = current_position
    
    print(f"✅ Saved position '{position_name}':")
    print(f"   {current_position}")

# Save to file
output_file = Path(__file__).parent / "positions.json"
with open(output_file, 'w') as f:
    json.dump(saved_positions, f, indent=2)

print("\n" + "="*60)
print(f"✅ Saved {len(saved_positions)} positions to: {output_file}")
print("="*60)
print("\nSaved positions:")
for name in saved_positions:
    print(f"  - {name}")
print("\nYou can now use these positions in your movement script!")
print("="*60 + "\n")

# Re-enable torque
robot.bus.enable_torque()

robot.disconnect()
print("Disconnected.")

