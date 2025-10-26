#!/usr/bin/env python3
"""
Test follower robot connection independently
"""
from lerobot.robots.so101_follower.config_so101_follower import SO101FollowerConfig
from lerobot.robots.so101_follower.so101_follower import SO101Follower

robot_config = SO101FollowerConfig(
    port="/dev/tty.usbmodem5A7A0186421",
    id="follower",
    use_degrees=True,
)

print("🤖 Testing follower robot connection...")
print(f"Port: {robot_config.port}\n")

try:
    robot = SO101Follower(robot_config)
    print("Connecting (no calibration)...")
    robot.connect(calibrate=False)
    print("✅ Connected!\n")
    
    print("Testing motor read...")
    obs = robot.get_observation()
    print("✅ Motor read successful!")
    print(f"Observation keys: {list(obs.keys())}\n")
    
    # Print some positions
    for key in list(obs.keys())[:3]:
        print(f"  {key}: {obs[key]}")
    
    robot.disconnect()
    print("\n✅ All tests passed!")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()

