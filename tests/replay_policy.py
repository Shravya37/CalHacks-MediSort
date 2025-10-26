#!/usr/bin/env python

"""
REPLAY POLICY - No Training Required!

This creates a "policy" that just replays a single recorded episode.
You can call it from code like a trained policy, but it requires NO training!

Perfect for:
- Fixed, repeatable tasks
- Quick deployment
- When you have one perfect demonstration
"""

import time

from lerobot.datasets.lerobot_dataset import LeRobotDataset
from lerobot.robots.so101_follower.config_so101_follower import SO101FollowerConfig
from lerobot.robots.so101_follower.so101_follower import SO101Follower
from lerobot.utils.constants import ACTION


class ReplayPolicy:
    """
    A simple policy that replays a recorded episode.
    No training required - just load and execute!
    """
    
    def __init__(self, dataset_repo_id: str, episode_index: int = 0):
        """
        Initialize replay policy from a recorded dataset.
        
        Args:
            dataset_repo_id: HuggingFace dataset ID (e.g., "tpbailey/medication_position1")
            episode_index: Which episode to replay (default: 0 = first episode)
        """
        print(f"📦 Loading episode {episode_index} from {dataset_repo_id}...")
        
        # Load the specific episode
        self.dataset = LeRobotDataset(dataset_repo_id, episodes=[episode_index])
        self.episode_index = episode_index
        
        # Filter to only this episode's frames
        episode_frames = self.dataset.hf_dataset.filter(
            lambda x: x["episode_index"] == episode_index
        )
        self.actions = episode_frames.select_columns(ACTION)
        
        # Store metadata
        self.num_frames = len(episode_frames)
        self.fps = self.dataset.fps
        self.current_step = 0
        
        print(f"✅ Loaded {self.num_frames} frames (duration: {self.num_frames/self.fps:.1f}s)")
    
    def reset(self):
        """Reset to beginning of episode."""
        self.current_step = 0
    
    def get_action(self) -> dict:
        """
        Get the next action in the recorded sequence.
        
        Returns:
            dict: Action dictionary with motor positions
        """
        if self.current_step >= self.num_frames:
            # Episode finished - could loop or stop
            self.current_step = 0  # Loop back to start
        
        # Get action for current step
        action_dict = {
            name: float(self.actions[self.current_step][ACTION][i])
            for i, name in enumerate(self.dataset.features[ACTION]["names"])
        }
        
        self.current_step += 1
        return action_dict
    
    def execute(self, robot, loop: bool = False):
        """
        Execute the entire episode on the robot.
        
        Args:
            robot: SO101Follower robot instance
            loop: If True, loop the episode forever
        """
        print(f"\n🎬 Executing episode {self.episode_index}...")
        print(f"⏱️  Duration: {self.num_frames / self.fps:.1f} seconds")
        
        try:
            while True:
                self.reset()
                
                for step in range(self.num_frames):
                    start_time = time.perf_counter()
                    
                    # Get next action
                    action = self.get_action()
                    
                    # Send to robot
                    robot.send_action(action)
                    
                    # Maintain FPS
                    elapsed = time.perf_counter() - start_time
                    sleep_time = max(0, (1.0 / self.fps) - elapsed)
                    time.sleep(sleep_time)
                    
                    # Progress
                    if step % 50 == 0:
                        progress = (step / self.num_frames) * 100
                        print(f"  Progress: {progress:.1f}%")
                
                print(f"✅ Episode complete!")
                
                # If not looping, break
                if not loop:
                    break
                else:
                    print("🔄 Looping...")
                    time.sleep(1)
                    
        except KeyboardInterrupt:
            print("\n⚠️  Execution interrupted")


# ========================================
# Example Usage
# ========================================

if __name__ == "__main__":
    # Configuration
    DATASET_REPO_ID = "tpbailey/medication_replay_position3"  # Your dataset
    EPISODE_INDEX = 0  # Which episode (0 = first)
    
    robot_config = SO101FollowerConfig(
        port="/dev/tty.usbmodem5A7A0186421",
        id="follower",
        use_degrees=True,
    )
    
    # Connect to robot
    print("🤖 Connecting to robot...")
    robot = SO101Follower(robot_config)
    robot.connect(calibrate=False)
    print("✅ Robot connected!")
    
    # Create replay policy (NO TRAINING!)
    policy = ReplayPolicy(DATASET_REPO_ID, EPISODE_INDEX)
    
    print("\n" + "=" * 60)
    print("  REPLAY POLICY READY")
    print("=" * 60)
    print("This policy will replay your recorded episode.")
    print("No training was needed!")
    print("=" * 60)
    
    input("\nPress ENTER to execute (Ctrl+C to cancel)...")
    
    try:
        # Execute the policy
        policy.execute(robot, loop=False)  # Set loop=True to repeat forever
        
    finally:
        robot.disconnect()
        print("\n👋 Disconnected.")


'''
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.id=follower \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=leader \
    --dataset.repo_id=tpbailey/medication_replay_position3 \
    --dataset.num_episodes=1 \
    --dataset.single_task="Move Bottle to Position 3" \
    --dataset.video=false \
    --dataset.episode_time_s=40 \
    --dataset.reset_time_s=20
'''