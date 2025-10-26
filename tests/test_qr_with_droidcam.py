#!/usr/bin/env python

"""
TEST QR CODE SCANNING WITH DROIDCAM

This script scans QR codes using your Android phone via DroidCam.

Setup:
1. Install DroidCam on Android phone
2. Install DroidCam client on laptop
3. Start DroidCam on both devices
4. Install dependencies: pip install opencv-python pyzbar
5. Run this script!
"""

import json
import sys

try:
    import cv2
except ImportError:
    print("❌ OpenCV not installed!")
    print("Install it with: pip install opencv-python")
    sys.exit(1)

try:
    from pyzbar import pyzbar
except ImportError:
    print("❌ pyzbar not installed!")
    print("Install it with: pip install pyzbar")
    print("\nOn macOS, you might also need:")
    print("  brew install zbar")
    print("\nOn Ubuntu:")
    print("  sudo apt-get install libzbar0")
    sys.exit(1)


def find_droidcam_camera():
    """
    Find which camera index corresponds to DroidCam.
    
    Returns:
        int: Camera index, or None if not found
    """
    print("\n🔍 Searching for DroidCam camera...")
    
    for i in range(10):  # Try first 10 camera indices
        cap = cv2.VideoCapture(i)
        ret, frame = cap.read()
        
        if ret:
            height, width = frame.shape[:2]
            print(f"\n📷 Camera {i} found:")
            print(f"   Resolution: {width}x{height}")
            print(f"   Is this DroidCam? (you should see phone camera view)")
            
            # Show preview
            cv2.imshow(f'Camera {i} Preview - Is this DroidCam? (Press Y for yes, N for no)', frame)
            key = cv2.waitKey(0)
            cv2.destroyAllWindows()
            cap.release()
            
            if key == ord('y') or key == ord('Y'):
                print(f"✅ Using camera {i}")
                return i
            else:
                print(f"   Skipping camera {i}")
        else:
            cap.release()
    
    print("\n❌ DroidCam camera not found!")
    print("\nMake sure:")
    print("1. DroidCam app is running on your phone")
    print("2. DroidCam client is connected on laptop")
    print("3. You clicked 'Start' in DroidCam client")
    return None


def scan_qr_code(camera_index):
    """
    Scan QR code using specified camera.
    
    Args:
        camera_index: Camera index to use
        
    Returns:
        dict: Decoded QR code data
    """
    print("\n" + "=" * 60)
    print("  QR CODE SCANNER - DroidCam Mode")
    print("=" * 60)
    print("\n📱 Hold QR code up to your phone's camera")
    print("💡 Make sure QR code is in focus and well-lit")
    print("🔴 Press 'Q' to quit\n")
    print("=" * 60)
    
    cap = cv2.VideoCapture(camera_index)
    
    # Set resolution (optional - adjust if needed)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    
    found_qr = False
    qr_data = None
    
    while True:
        ret, frame = cap.read()
        
        if not ret:
            print("❌ Failed to read from camera!")
            break
        
        # Try to decode QR codes
        decoded_objects = pyzbar.decode(frame)
        
        # Draw rectangles around detected QR codes
        for obj in decoded_objects:
            # Draw box around QR code
            points = obj.polygon
            if len(points) == 4:
                pts = [(point.x, point.y) for point in points]
                for i in range(4):
                    cv2.line(frame, pts[i], pts[(i+1) % 4], (0, 255, 0), 3)
            
            # Get QR code data
            qr_data_str = obj.data.decode('utf-8')
            
            # Display on frame
            cv2.putText(frame, "QR Code Detected!", (50, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            print(f"\n✅ QR Code detected: {qr_data_str}")
            
            try:
                # Parse JSON
                qr_data = json.loads(qr_data_str)
                found_qr = True
            except json.JSONDecodeError:
                print(f"⚠️  Not valid JSON. Raw data: {qr_data_str}")
                qr_data = {"raw": qr_data_str}
                found_qr = True
        
        # Add instructions to frame
        if not found_qr:
            cv2.putText(frame, "Hold QR code up to camera", (50, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            cv2.putText(frame, "Press 'Q' to quit", (50, 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Show camera feed
        cv2.imshow('QR Scanner - DroidCam (Press Q to quit)', frame)
        
        # Check for key press
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == ord('Q'):
            print("\n⚠️  Cancelled by user")
            break
        
        # If QR found, wait a moment then exit
        if found_qr:
            cv2.waitKey(2000)  # Show for 2 seconds
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    return qr_data


def main():
    print("\n" + "=" * 60)
    print("  QR CODE SCANNER - DroidCam Setup")
    print("=" * 60)
    print("\nThis will help you scan QR codes using DroidCam")
    print("\nPrerequisites:")
    print("  ✅ DroidCam app running on Android phone")
    print("  ✅ DroidCam client connected on laptop")
    print("  ✅ pip install opencv-python pyzbar")
    print("=" * 60)
    
    input("\nPress ENTER when DroidCam is connected...")
    
    # Find DroidCam camera
    camera_index = find_droidcam_camera()
    
    if camera_index is None:
        print("\n❌ Could not find DroidCam camera!")
        print("\nTroubleshooting:")
        print("1. Make sure DroidCam client shows 'Connected'")
        print("2. Try restarting DroidCam on both devices")
        print("3. Check if another app is using the camera")
        return
    
    # Scan QR code
    qr_data = scan_qr_code(camera_index)
    
    if qr_data:
        print("\n" + "=" * 60)
        print("  QR CODE DATA")
        print("=" * 60)
        for key, value in qr_data.items():
            print(f"  {key}: {value}")
        print("=" * 60)
        
        # Validate position
        if "position" in qr_data:
            position = qr_data["position"]
            if isinstance(position, int) and 1 <= position <= 5:
                print(f"\n✅ Valid position: {position}")
                print(f"   Robot would deliver to Position {position}")
            else:
                print(f"\n⚠️  Invalid position: {position}")
                print("   Position must be integer between 1-5")
        
        # Ask to scan another
        print("\n" + "-" * 60)
        another = input("\nScan another QR code? (y/n): ").strip().lower()
        if another == 'y':
            scan_qr_code(camera_index)
    else:
        print("\n❌ No QR code scanned")
    
    print("\n✅ QR scanning test complete!")
    print("\nNext steps:")
    print("1. Generate QR codes: python tests/generate_qr_codes.py")
    print("2. Record episodes: lerobot-record")
    print("3. Run full system: python tests/qr_replay_delivery.py")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

