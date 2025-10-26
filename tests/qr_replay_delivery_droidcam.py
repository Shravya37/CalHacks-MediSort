#!/usr/bin/env python

"""
QR CODE MEDICATION DELIVERY - DroidCam Version

Fully automated: Scan QR with phone → Robot delivers
No manual entry needed!

Setup:
1. Install: pip install opencv-python pyzbar
2. Start DroidCam on phone and laptop
3. Record episodes for each position
4. Run this script!
"""

import json
import time
import sys

# Import OpenCV and pyzbar
try:
    import cv2
    from pyzbar import pyzbar
except ImportError:
    print("❌ Missing dependencies!")
    print("Install: pip install opencv-python pyzbar")
    sys.exit(1)

from lerobot.datasets.lerobot_dataset import LeRobotDataset
from lerobot.robots.so101_follower.config_so101_follower import SO101FollowerConfig
from lerobot.robots.so101_follower.so101_follower import SO101Follower
from lerobot.utils.constants import ACTION


# ========================================
# ReplayPolicy Class
# ========================================

class ReplayPolicy:
    """Replay policy - just plays back recorded episode."""
    
    def __init__(self, dataset_repo_id: str, episode_index: int = 0):
        self.dataset = LeRobotDataset(dataset_repo_id, episodes=[episode_index])
        episode_frames = self.dataset.hf_dataset.filter(
            lambda x: x["episode_index"] == episode_index
        )
        self.actions = episode_frames.select_columns(ACTION)
        self.num_frames = len(episode_frames)
        self.fps = self.dataset.fps
        self.current_step = 0
    
    def reset(self):
        self.current_step = 0
    
    def get_action(self) -> dict:
        if self.current_step >= self.num_frames:
            self.current_step = 0
        
        action_dict = {
            name: float(self.actions[self.current_step][ACTION][i])
            for i, name in enumerate(self.dataset.features[ACTION]["names"])
        }
        self.current_step += 1
        return action_dict


# ========================================
# QR Scanner with DroidCam
# ========================================

def scan_qr_code_droidcam(camera_index: int):
    """
    Scan QR code using DroidCam.
    
    Args:
        camera_index: Camera index for DroidCam (e.g., 1, 2, 3)
        
    Returns:
        dict: Decoded QR data with position number
    """
    print("\n📷 Opening DroidCam for QR scanning...")
    print("📱 Hold QR code up to phone camera")
    print("💡 Press 'Q' to cancel\n")
    
    cap = cv2.VideoCapture(camera_index)
    
    if not cap.isOpened():
        print(f"❌ Could not open camera {camera_index}")
        print("\nMake sure DroidCam is connected!")
        return None
    
    qr_data = None
    
    while True:
        ret, frame = cap.read()
        
        if not ret:
            print("❌ Failed to read from camera!")
            break
        
        # Try to decode QR codes
        decoded_objects = pyzbar.decode(frame)
        
        for obj in decoded_objects:
            # Draw box around QR code
            points = obj.polygon
            if len(points) == 4:
                pts = [(point.x, point.y) for point in points]
                for i in range(4):
                    cv2.line(frame, pts[i], pts[(i+1) % 4], (0, 255, 0), 3)
            
            # Get data
            qr_data_str = obj.data.decode('utf-8')
            
            try:
                qr_data = json.loads(qr_data_str)
                print(f"✅ QR Code detected!")
                cv2.putText(frame, "QR DETECTED!", (50, 50), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            except json.JSONDecodeError:
                print(f"⚠️  Invalid QR format: {qr_data_str}")
        
        # Show instructions
        if qr_data is None:
            cv2.putText(frame, "Hold QR code to camera", (50, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        
        cv2.imshow('QR Scanner (Press Q to cancel)', frame)
        
        # Check for quit or QR found
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("\n⚠️  Cancelled")
            break
        
        if qr_data:
            cv2.waitKey(1000)  # Show for 1 second
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    return qr_data


# ========================================
# Configuration
# ========================================

# Camera index for DroidCam (change this to match your setup)
DROIDCAM_CAMERA_INDEX = 1  # Try 0, 1, 2, 3 until you find DroidCam

# Dataset recordings (one episode each)
RECORDINGS = {
    1: "tpbailey/position1_recording",
    2: "tpbailey/position2_recording",
    3: "tpbailey/position3_recording",
    4: "tpbailey/position4_recording",
    5: "tpbailey/position5_recording",
}

robot_config = SO101FollowerConfig(
    port="/dev/tty.usbmodem5A7A0186421",
    id="follower",
    use_degrees=True,
)

# ========================================
# Setup
# ========================================

print("\n" + "=" * 60)
print("  QR MEDICATION DELIVERY - DroidCam Mode")
print("=" * 60)

# Test camera first
print("\n🔍 Testing DroidCam connection...")
test_cap = cv2.VideoCapture(DROIDCAM_CAMERA_INDEX)
ret, frame = test_cap.read()
test_cap.release()

if not ret:
    print(f"❌ Camera {DROIDCAM_CAMERA_INDEX} not available!")
    print("\nTroubleshooting:")
    print("1. Start DroidCam on phone")
    print("2. Connect DroidCam client on laptop")
    print("3. Click 'Start'")
    print(f"4. Change DROIDCAM_CAMERA_INDEX in script if needed")
    sys.exit(1)

print(f"✅ DroidCam camera {DROIDCAM_CAMERA_INDEX} connected!")

# Connect robot
print("\n🤖 Connecting to robot...")
robot = SO101Follower(robot_config)
robot.connect(calibrate=False)
print("✅ Robot connected!")

# Load policies
print("\n📦 Loading replay policies...")
policies = {}

for position_id, dataset_id in RECORDINGS.items():
    try:
        policies[position_id] = ReplayPolicy(dataset_id, episode_index=0)
        print(f"  ✅ Position {position_id} ready")
    except Exception as e:
        print(f"  ⚠️  Position {position_id} not found: {e}")

if not policies:
    print("\n❌ No recordings found! Record episodes first:")
    print("lerobot-record ... --dataset.num_episodes=1")
    robot.disconnect()
    sys.exit(1)

print(f"\n✅ System ready! {len(policies)} positions loaded")

# ========================================
# Delivery Function
# ========================================

def deliver_medication(position_id: int) -> bool:
    """Execute delivery by replaying recorded episode."""
    
    if position_id not in policies:
        print(f"❌ No recording for position {position_id}")
        return False
    
    print(f"\n🚀 Executing delivery to Position {position_id}...")
    
    policy = policies[position_id]
    policy.reset()
    
    try:
        for step in range(policy.num_frames):
            start_time = time.perf_counter()
            action = policy.get_action()
            robot.send_action(action)
            
            elapsed = time.perf_counter() - start_time
            time.sleep(max(0, (1.0 / policy.fps) - elapsed))
            
            if step % 50 == 0:
                progress = (step / policy.num_frames) * 100
                print(f"  {progress:.0f}% complete")
        
        print(f"✅ Delivery to Position {position_id} complete!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

# ========================================
# Main Loop
# ========================================

print("\n" + "=" * 60)
print("  SYSTEM READY - FULLY AUTOMATED")
print("=" * 60)
print("\nJust hold QR codes up to your phone camera!")
print("Robot will automatically deliver to the right position.")
print("=" * 60)

try:
    while True:
        # Scan QR code automatically
        qr_data = scan_qr_code_droidcam(DROIDCAM_CAMERA_INDEX)
        
        if qr_data is None:
            break  # User cancelled
        
        # Extract info
        position = qr_data.get("position")
        patient_name = qr_data.get("patient_name", "Unknown")
        medication = qr_data.get("medication", "Unknown")
        
        print("\n" + "-" * 60)
        print(f"  📋 Patient: {patient_name}")
        print(f"  💊 Medication: {medication}")
        print(f"  📍 Position: {position}")
        print("-" * 60)
        
        if not isinstance(position, int) or position not in policies:
            print(f"\n❌ Invalid position: {position}")
            continue
        
        # Execute delivery
        success = deliver_medication(position)
        
        if success:
            print(f"\n🎉 Delivered to {patient_name}!")
        
        print("\n📷 Scan next QR code or press Ctrl+C to exit...")

except KeyboardInterrupt:
    print("\n\n⚠️  System stopped")
finally:
    robot.disconnect()
    cv2.destroyAllWindows()
    print("\n👋 Goodbye!")

