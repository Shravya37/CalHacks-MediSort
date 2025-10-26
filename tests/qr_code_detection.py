#!/usr/bin/env python3
"""
QR Code Detection Script
Detects and decodes QR codes from camera feed in real-time.
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple

try:
    from pyzbar import pyzbar
    PYZBAR_AVAILABLE = True
except ImportError:
    PYZBAR_AVAILABLE = False
    print("WARNING: pyzbar not installed. Install with: pip install pyzbar")
    print("Falling back to OpenCV QR detector (less reliable)")


class QRCodeDetector:
    """Detect and decode QR codes from camera feed."""
    
    def __init__(self, camera_index: int = 0):
        """Initialize QR code detector."""
        self.cap = cv2.VideoCapture(camera_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        # Initialize OpenCV QR detector as fallback
        self.cv_detector = cv2.QRCodeDetector()
        
        # Store detected QR codes history
        self.qr_history = []
        self.max_history = 10
        
    def detect_with_pyzbar(self, frame) -> List[Dict]:
        """Detect QR codes using pyzbar library (more reliable)."""
        if not PYZBAR_AVAILABLE:
            return []
        
        # Decode QR codes
        decoded_objects = pyzbar.decode(frame)
        
        results = []
        for obj in decoded_objects:
            # Get bounding box
            points = obj.polygon
            if len(points) == 4:
                pts = [(point.x, point.y) for point in points]
            else:
                # Fallback to rect if polygon has unexpected shape
                x, y, w, h = obj.rect
                pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
            
            # Get data
            data = obj.data.decode('utf-8')
            qr_type = obj.type
            
            results.append({
                'data': data,
                'type': qr_type,
                'points': pts,
                'rect': obj.rect
            })
        
        return results
    
    def detect_with_opencv(self, frame) -> List[Dict]:
        """Detect QR codes using OpenCV (fallback method)."""
        # Detect and decode
        data, points, _ = self.cv_detector.detectAndDecode(frame)
        
        results = []
        if data and points is not None:
            points = points[0].astype(int)
            pts = [(int(p[0]), int(p[1])) for p in points]
            
            # Calculate bounding rect
            x = min(p[0] for p in pts)
            y = min(p[1] for p in pts)
            w = max(p[0] for p in pts) - x
            h = max(p[1] for p in pts) - y
            
            results.append({
                'data': data,
                'type': 'QR_CODE',
                'points': pts,
                'rect': (x, y, w, h)
            })
        
        return results
    
    def detect_qr_codes(self, frame) -> List[Dict]:
        """Detect QR codes using best available method."""
        if PYZBAR_AVAILABLE:
            return self.detect_with_pyzbar(frame)
        else:
            return self.detect_with_opencv(frame)
    
    def draw_qr_codes(self, frame, qr_codes: List[Dict]) -> np.ndarray:
        """Draw detected QR codes on frame."""
        display_frame = frame.copy()
        
        for qr in qr_codes:
            points = qr['points']
            data = qr['data']
            
            # Draw polygon around QR code
            pts = np.array(points, dtype=np.int32)
            cv2.polylines(display_frame, [pts], True, (0, 255, 0), 3)
            
            # Draw corner circles
            for point in points:
                cv2.circle(display_frame, point, 5, (0, 0, 255), -1)
            
            # Get rectangle for text background
            x, y, w, h = qr['rect']
            
            # Draw semi-transparent background for text
            overlay = display_frame.copy()
            cv2.rectangle(overlay, (x, y - 40), (x + w, y), (0, 255, 0), -1)
            cv2.addWeighted(overlay, 0.3, display_frame, 0.7, 0, display_frame)
            
            # Draw QR code type
            cv2.putText(display_frame, f"Type: {qr['type']}", 
                       (x, y - 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)
            
            # Draw QR code data (truncate if too long)
            display_data = data if len(data) <= 30 else data[:27] + "..."
            cv2.putText(display_frame, f"Data: {display_data}", 
                       (x, y - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)
            
            # Draw center point
            center_x = x + w // 2
            center_y = y + h // 2
            cv2.circle(display_frame, (center_x, center_y), 5, (255, 0, 255), -1)
            cv2.putText(display_frame, f"({center_x}, {center_y})", 
                       (center_x + 10, center_y), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.4, (255, 0, 255), 1)
        
        return display_frame
    
    def add_to_history(self, qr_code: Dict):
        """Add detected QR code to history."""
        # Check if this QR code is already in recent history
        for item in self.qr_history[-5:]:  # Check last 5 items
            if item['data'] == qr_code['data']:
                return  # Already detected recently
        
        self.qr_history.append(qr_code)
        if len(self.qr_history) > self.max_history:
            self.qr_history.pop(0)
        
        print(f"\n{'='*60}")
        print(f"NEW QR CODE DETECTED!")
        print(f"Type: {qr_code['type']}")
        print(f"Data: {qr_code['data']}")
        print(f"Position: {qr_code['rect']}")
        print(f"{'='*60}\n")
    
    def run(self):
        """Main detection loop."""
        print("QR Code Detection Started")
        print("=" * 60)
        print("Controls:")
        print("  'q' - Quit")
        print("  'h' - Show history")
        print("  'c' - Clear history")
        print("=" * 60)
        
        if not PYZBAR_AVAILABLE:
            print("\nWARNING: Using OpenCV detector (less reliable)")
            print("For better detection, install pyzbar:")
            print("  pip install pyzbar")
            print("=" * 60)
        
        frame_count = 0
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("Failed to read frame from camera")
                break
            
            frame_count += 1
            
            # Detect QR codes
            qr_codes = self.detect_qr_codes(frame)
            
            # Add new QR codes to history
            for qr in qr_codes:
                self.add_to_history(qr)
            
            # Draw QR codes on frame
            display_frame = self.draw_qr_codes(frame, qr_codes)
            
            # Add status text
            status_text = f"QR Codes: {len(qr_codes)} | Frame: {frame_count}"
            cv2.putText(display_frame, status_text, 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Add detection method indicator
            method = "pyzbar" if PYZBAR_AVAILABLE else "opencv"
            cv2.putText(display_frame, f"Method: {method}", 
                       (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
            
            # Display frame
            cv2.imshow('QR Code Detection', display_frame)
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("\nQuitting...")
                break
            elif key == ord('h'):
                print("\n" + "=" * 60)
                print("QR CODE HISTORY:")
                if self.qr_history:
                    for i, qr in enumerate(self.qr_history, 1):
                        print(f"{i}. {qr['type']}: {qr['data']}")
                else:
                    print("No QR codes detected yet")
                print("=" * 60 + "\n")
            elif key == ord('c'):
                self.qr_history.clear()
                print("\nHistory cleared!\n")
        
        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()
        
        # Print final summary
        print("\n" + "=" * 60)
        print("DETECTION SUMMARY")
        print("=" * 60)
        print(f"Total unique QR codes detected: {len(self.qr_history)}")
        if self.qr_history:
            print("\nDetected QR codes:")
            for i, qr in enumerate(self.qr_history, 1):
                print(f"{i}. {qr['data']}")
        print("=" * 60)


# Main execution
if __name__ == "__main__":
    detector = QRCodeDetector(camera_index=0)
    detector.run()

