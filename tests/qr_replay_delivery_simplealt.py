133
#!/usr/bin/env python

"""
QR CODE MEDICATION DELIVERY - Medication-Based Sorting

Uses OpenCV's built-in QR detector - ONLY opencv-python required!

MEDICATION MAPPING (7 medications → 3 positions):
  Position 1: lisinopril, amlodipine, losartan
  Position 2: omeprazole, rosuvastin
  Position 3: sertraline, metformin

How it works:
1. Scan QR code containing medication name (lowercase)
2. Look up which position that medication belongs to
3. Execute recorded movement for that position

Setup:
1. pip install opencv-python qrcode pillow
2. Start DroidCam
3. Run this script!
"""

import json
import time
import sys

try:
    import cv2
except ImportError:
    print("❌ Missing dependencies!")
    print("Install: pip install opencv-python qrcode pillow")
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
# QR Scanner with OpenCV (no zbar!)
# ========================================

def scan_qr_code_simple(camera_index: int):
    """
    Scan QR code using OpenCV's built-in detector (no zbar required!).
    
    Args:
        camera_index: Camera index for DroidCam
        
    Returns:
        dict: Decoded QR data
    """
    print("\n📷 Opening camera for QR scanning...")
    print("📱 Hold QR code up to phone camera")
    print("💡 Press 'Q' to cancel\n")
    
    # Initialize OpenCV QR detector
    qr_detector = cv2.QRCodeDetector()
    cap = cv2.VideoCapture(camera_index)
    
    if not cap.isOpened():
        print(f"❌ Could not open camera {camera_index}")
        return None
    
    qr_data = None
    
    while True:
        ret, frame = cap.read()
        
        if not ret:
            print("❌ Failed to read from camera!")
            break
        
        # Detect and decode QR code using OpenCV
        data, bbox, _ = qr_detector.detectAndDecode(frame)
        
        if data:
            print(f"✅ QR Code detected: {data}")
            
            try:
                qr_data = json.loads(data)
                cv2.putText(frame, "QR DETECTED!", (50, 50), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            except json.JSONDecodeError:
                print(f"⚠️  Invalid QR format: {data}")
        
        # Show instructions
        if qr_data is None:
            cv2.putText(frame, "Hold QR code to camera", (50, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            cv2.putText(frame, "Press Q to cancel", (50, 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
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

# Camera index for DroidCam
# Change this to match your DroidCam camera:
# - Camera 0 = Usually laptop's built-in camera
# - Camera 1 = Usually DroidCam (but can change)
# - Camera 2 = Another external camera
CAMERA_INDEX = 1  # Try 2 if 1 is the laptop camera

# Medication name to position mapping
# Maps medication name (lowercase) to position number (1, 2, or 3)
MEDICATION_MAP = {
    # Position 1: Blood pressure medications
    "lisinopril": 1,
    "amlodipine": 1,
    
    # Position 2: Digestive/Cholesterol medications
    "omeprazole": 2,
    "rosuvastatin": 2,
    
    # Position 3: Mental health/Diabetes medications
    "sertraline": 3,
    "metformin": 3,
    "losartan": 3,
}

# Dataset recordings (only 3 positions)
RECORDINGS = {
    1: "tpbailey/medication_replayalt_position1",
    2: "tpbailey/medication_replayalt_position2",
    3: "tpbailey/medication_replayalt_position3",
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
print("  QR MEDICATION DELIVERY - OpenCV Version")
print("  (No Homebrew, zbar, or qreader needed!)")
print("=" * 60)

# Test camera
print("\n🔍 Testing camera connection...")
test_cap = cv2.VideoCapture(CAMERA_INDEX)
ret, frame = test_cap.read()
test_cap.release()

if not ret:
    print(f"❌ Camera {CAMERA_INDEX} not available!")
    print("\nTry different camera index:")
    for i in range(5):
        cap = cv2.VideoCapture(i)
        ret, _ = cap.read()
        if ret:
            print(f"  ✅ Camera {i} works")
        cap.release()
    print(f"\nUpdate CAMERA_INDEX in script to working camera number")
    sys.exit(1)

print(f"✅ Camera {CAMERA_INDEX} connected!")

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
        print(f"  ⚠️  Position {position_id}: {e}")

if not policies:
    print("\n❌ No recordings found!")
    robot.disconnect()
    sys.exit(1)

print(f"\n✅ System ready! {len(policies)} positions loaded")

# ========================================
# Delivery Function
# ========================================

def deliver_medication(position_id: int) -> bool:
    """Execute delivery."""
    
    if position_id not in policies:
        print(f"❌ No recording for position {position_id}")
        return False
    
    print(f"\n🚀 Delivering to Position {position_id}...")
    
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
        
        print(f"✅ Delivery complete!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

# ========================================
# Main Loop
# ========================================

print("\n" + "=" * 60)
print("  FULLY AUTOMATED - USES OPENCV ONLY!")
print("=" * 60)
print("\nHold QR codes up to camera - robot will deliver!")
print("=" * 60)

try:
    while True:
        # Scan QR code
        qr_data = scan_qr_code_simple(CAMERA_INDEX)
        
        if qr_data is None:
            break
        
        # Extract medication name from QR code
        medication = qr_data.get("medication", "").lower().strip()
        patient_name = qr_data.get("patient_name", "Unknown")
        
        print("\n" + "-" * 60)
        print(f"  📋 Patient: {patient_name}")
        print(f"  💊 Medication: {medication}")
        
        # Look up which position this medication belongs to
        position = MEDICATION_MAP.get(medication)
        
        if position is None:
            print(f"\n❌ Unknown medication: '{medication}'")
            print(f"Known medications: {list(MEDICATION_MAP.keys())}")
            continue
        
        print(f"  📍 Position: {position}")
        print("-" * 60)
        
        if position not in policies:
            print(f"\n❌ Position {position} not available!")
            continue
        
        # Deliver
        success = deliver_medication(position)
        
        if success:
            print(f"\n🎉 Delivered {medication} to {patient_name}!")
        
        print("\n📷 Ready for next QR code...")

except KeyboardInterrupt:
    print("\n\n⚠️  System stopped")
finally:
    robot.disconnect()
    cv2.destroyAllWindows()
    print("\n👋 Goodbye!")

