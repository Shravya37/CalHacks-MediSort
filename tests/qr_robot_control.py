#!/usr/bin/env python3
"""
QR Code Robot Control
Use QR codes to control the SO101 robot arm.
Different QR codes trigger different robot actions.
"""

import cv2
import numpy as np
import time
from typing import Dict, Optional

try:
    from pyzbar import pyzbar
    PYZBAR_AVAILABLE = True
except ImportError:
    PYZBAR_AVAILABLE = False
    print("WARNING: pyzbar not installed. Using OpenCV detector.")

# Uncomment these when you want to use the robot
# from lerobot.robots.so101_follower.so101_follower import SO101Follower
# from lerobot.robots.so101_follower.config_so101_follower import SO101FollowerConfig


class QRRobotController:
    """Control robot based on detected QR codes."""
    
    def __init__(self, robot_port: Optional[str] = None, use_robot: bool = False):
        """Initialize QR robot controller."""
        # Camera setup
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        # QR detector
        self.cv_detector = cv2.QRCodeDetector()
        
        # Robot setup
        self.use_robot = use_robot
        self.robot = None
        self.robot_connected = False
        
        if use_robot and robot_port:
            self.setup_robot(robot_port)
        
        # Define QR code actions
        self.qr_actions = {
            'HOME': self.action_home,
            'OPEN': self.action_open_gripper,
            'CLOSE': self.action_close_gripper,
            'UP': self.action_move_up,
            'DOWN': self.action_move_down,
            'LEFT': self.action_move_left,
            'RIGHT': self.action_move_right,
            'WAVE': self.action_wave,
            'RESET': self.action_reset,
        }
        
        # Robot positions (in degrees)
        self.positions = {
            'home': {
                'shoulder_pan.pos': 0.0,
                'shoulder_lift.pos': -30.0,
                'elbow_flex.pos': 60.0,
                'wrist_flex.pos': -30.0,
                'wrist_roll.pos': 0.0,
                'gripper.pos': 0.0
            },
            'wave': {
                'shoulder_pan.pos': 0.0,
                'shoulder_lift.pos': 0.0,
                'elbow_flex.pos': 90.0,
                'wrist_flex.pos': 0.0,
                'wrist_roll.pos': 0.0,
                'gripper.pos': 0.0
            }
        }
        
        self.last_action_time = 0
        self.action_cooldown = 2.0  # seconds between actions
    
    def setup_robot(self, robot_port: str):
        """Setup robot connection."""
        try:
            # Uncomment when using robot
            # robot_config = SO101FollowerConfig(
            #     port=robot_port,
            #     id="qr_controlled_robot",
            #     use_degrees=True
            # )
            # self.robot = SO101Follower(robot_config)
            # self.robot.connect()
            # self.robot_connected = True
            print(f"Robot connected on {robot_port}")
        except Exception as e:
            print(f"Failed to connect robot: {e}")
            self.robot_connected = False
    
    def detect_qr_code(self, frame) -> Optional[Dict]:
        """Detect QR code in frame."""
        if PYZBAR_AVAILABLE:
            decoded = pyzbar.decode(frame)
            if decoded:
                obj = decoded[0]
                return {
                    'data': obj.data.decode('utf-8'),
                    'points': [(p.x, p.y) for p in obj.polygon],
                    'rect': obj.rect
                }
        else:
            data, points, _ = self.cv_detector.detectAndDecode(frame)
            if data and points is not None:
                points = points[0].astype(int)
                pts = [(int(p[0]), int(p[1])) for p in points]
                x = min(p[0] for p in pts)
                y = min(p[1] for p in pts)
                w = max(p[0] for p in pts) - x
                h = max(p[1] for p in pts) - y
                return {
                    'data': data,
                    'points': pts,
                    'rect': (x, y, w, h)
                }
        return None
    
    def can_execute_action(self) -> bool:
        """Check if enough time has passed since last action."""
        current_time = time.time()
        if current_time - self.last_action_time >= self.action_cooldown:
            self.last_action_time = current_time
            return True
        return False
    
    # Robot action methods
    def action_home(self):
        """Move robot to home position."""
        print("ACTION: Moving to HOME position")
        if self.robot_connected:
            # self.robot.send_action(self.positions['home'])
            pass
    
    def action_open_gripper(self):
        """Open gripper."""
        print("ACTION: Opening gripper")
        if self.robot_connected:
            # pos = self.positions['home'].copy()
            # pos['gripper.pos'] = 0.0
            # self.robot.send_action(pos)
            pass
    
    def action_close_gripper(self):
        """Close gripper."""
        print("ACTION: Closing gripper")
        if self.robot_connected:
            # pos = self.positions['home'].copy()
            # pos['gripper.pos'] = 100.0
            # self.robot.send_action(pos)
            pass
    
    def action_move_up(self):
        """Move robot up."""
        print("ACTION: Moving UP")
        if self.robot_connected:
            # Adjust shoulder_lift
            pass
    
    def action_move_down(self):
        """Move robot down."""
        print("ACTION: Moving DOWN")
        if self.robot_connected:
            # Adjust shoulder_lift
            pass
    
    def action_move_left(self):
        """Move robot left."""
        print("ACTION: Moving LEFT")
        if self.robot_connected:
            # Adjust shoulder_pan
            pass
    
    def action_move_right(self):
        """Move robot right."""
        print("ACTION: Moving RIGHT")
        if self.robot_connected:
            # Adjust shoulder_pan
            pass
    
    def action_wave(self):
        """Make robot wave."""
        print("ACTION: Waving")
        if self.robot_connected:
            # self.robot.send_action(self.positions['wave'])
            # time.sleep(1)
            # # Wave motion
            # for _ in range(3):
            #     pos = self.positions['wave'].copy()
            #     pos['wrist_roll.pos'] = 45.0
            #     self.robot.send_action(pos)
            #     time.sleep(0.5)
            #     pos['wrist_roll.pos'] = -45.0
            #     self.robot.send_action(pos)
            #     time.sleep(0.5)
            pass
    
    def action_reset(self):
        """Reset robot."""
        print("ACTION: Resetting")
        self.action_home()
    
    def execute_qr_action(self, qr_data: str):
        """Execute action based on QR code data."""
        if not self.can_execute_action():
            return
        
        # Check if QR code matches an action
        action_key = qr_data.upper().strip()
        if action_key in self.qr_actions:
            print(f"\n{'='*50}")
            print(f"QR CODE DETECTED: {action_key}")
            self.qr_actions[action_key]()
            print(f"{'='*50}\n")
        else:
            print(f"Unknown QR code: {qr_data}")
    
    def draw_qr_code(self, frame, qr_info: Dict) -> np.ndarray:
        """Draw QR code detection on frame."""
        display_frame = frame.copy()
        
        points = qr_info['points']
        data = qr_info['data']
        
        # Draw polygon
        pts = np.array(points, dtype=np.int32)
        cv2.polylines(display_frame, [pts], True, (0, 255, 0), 3)
        
        # Draw corners
        for point in points:
            cv2.circle(display_frame, point, 5, (0, 0, 255), -1)
        
        # Draw label
        x, y, w, h = qr_info['rect']
        cv2.rectangle(display_frame, (x, y - 40), (x + w, y), (0, 255, 0), -1)
        cv2.putText(display_frame, f"QR: {data}", 
                   (x, y - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
        
        # Check if this is a valid action
        if data.upper() in self.qr_actions:
            cv2.putText(display_frame, "VALID ACTION", 
                       (x, y + h + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        else:
            cv2.putText(display_frame, "Unknown", 
                       (x, y + h + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        
        return display_frame
    
    def run(self):
        """Main control loop."""
        print("QR Code Robot Control Started")
        print("=" * 60)
        print("Available QR codes:")
        for action in self.qr_actions.keys():
            print(f"  - {action}")
        print("\nControls:")
        print("  'q' - Quit")
        print("  'h' - Go to home position")
        print("=" * 60)
        
        if not self.use_robot:
            print("\nRUNNING IN DEMO MODE (no robot)")
            print("To use with robot, set use_robot=True and provide robot_port")
            print("=" * 60)
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("Failed to read frame")
                break
            
            # Detect QR code
            qr_info = self.detect_qr_code(frame)
            
            display_frame = frame.copy()
            
            if qr_info:
                # Draw QR code
                display_frame = self.draw_qr_code(frame, qr_info)
                
                # Execute action
                self.execute_qr_action(qr_info['data'])
            
            # Add status
            status = "Robot: " + ("Connected" if self.robot_connected else "Demo Mode")
            cv2.putText(display_frame, status, 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Show cooldown timer
            time_since_action = time.time() - self.last_action_time
            if time_since_action < self.action_cooldown:
                cooldown_text = f"Cooldown: {self.action_cooldown - time_since_action:.1f}s"
                cv2.putText(display_frame, cooldown_text, 
                           (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            
            # Display
            cv2.imshow('QR Robot Control', display_frame)
            
            # Handle keys
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('h'):
                self.action_home()
        
        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()
        if self.robot_connected:
            # self.robot.disconnect()
            print("Robot disconnected")


# Main execution
if __name__ == "__main__":
    # Demo mode (no robot)
    controller = QRRobotController(use_robot=False)
    
    # To use with robot, uncomment and update port:
    # controller = QRRobotController(
    #     robot_port="/dev/tty.usbmodem5A460814411",
    #     use_robot=True
    # )
    
    controller.run()

