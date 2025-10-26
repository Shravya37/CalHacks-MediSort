lerobot-teleoperate \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.id=black \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue \
    --display_data=true


# RECORDING: 5 Separate Datasets (30 episodes each)
# Better organization - easier to call specific positions in code

# Position 1
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --robot.id=black \
    --dataset.repo_id=tpbailey/medication_position1 \
    --dataset.num_episodes=30 \
    --dataset.single_task="Deliver medication to Position 1" \
    --display_data=true \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue

# Position 2
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --robot.id=black \
    --dataset.repo_id=tpbailey/medication_position2 \
    --dataset.num_episodes=1 \
    --dataset.single_task="Deliver medication to Position 2" \
    --display_data=true \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue

# Repeat for Positions 3, 4, 5
# See RECORDING_COMMANDS.md for all commands

lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.cameras="{laptop: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
    --robot.id=black \
    --dataset.repo_id=tpbailey/medication_position-test \
    --dataset.num_episodes=1 \
    --dataset.single_task="Deliver medication to Position 2" \
    --display_data=true \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=blue

# list out recordings
ls ~/.cache/huggingface/lerobot/tpbailey

