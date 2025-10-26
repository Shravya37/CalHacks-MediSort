import time

from lerobot.robots.so101_follower.config_so101_follower import SO101FollowerConfig
from lerobot.robots.so101_follower.so101_follower import SO101Follower

# config
robot_config = SO101FollowerConfig(
    port="/dev/tty.usbmodem5A7A0186421",
    id="follower",
    use_degrees=True,
)

robot = SO101Follower(robot_config)
robot.connect(calibrate=False)

# positions
default = {
    "shoulder_pan.pos": 0.0,
    "shoulder_lift.pos": 0.0,
    "elbow_flex.pos": 0.0,
    "wrist_flex.pos": 0.0,
    "wrist_roll.pos": 0.0,
    "gripper.pos": 0.0,  # Open (0-100 scale)
}

# Move some joints
position_2 = {
    "shoulder_pan.pos": 45.0,      # Rotate base 45 degrees
    "shoulder_lift.pos": -30.0,    # Lift shoulder
    "elbow_flex.pos": 60.0,        # Bend elbow
    "wrist_flex.pos": 20.0,        # Flex wrist
    "wrist_roll.pos": 0.0,
    "gripper.pos": 0.0,
}

open_gripper = {
    "shoulder_pan.pos": 0.0,
    "shoulder_lift.pos": 0.0,
    "elbow_flex.pos": 0.0,
    "wrist_flex.pos": 0.0,
    "wrist_roll.pos": 0.0,
    "gripper.pos": 80.0,
}

close_gripper = {
    "shoulder_pan.pos": 0.0,
    "shoulder_lift.pos": 0.0,
    "elbow_flex.pos": 0.0,
    "wrist_flex.pos": 0.0,
    "wrist_roll.pos": 0.0,
    "gripper.pos": 0.0,
}

robot.send_action(default)
time.sleep(2)
robot.send_action(open_gripper)
time.sleep(2)
robot.send_action(close_gripper)
time.sleep(2)

robot.disconnect()
print("Disconnected.")