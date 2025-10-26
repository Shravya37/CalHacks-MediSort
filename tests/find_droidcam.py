#!/usr/bin/env python3
"""
Find which camera index is DroidCam
"""
import cv2
import time

print("\n" + "=" * 60)
print("  FIND DROIDCAM CAMERA")
print("=" * 60)
print("\nTesting cameras 0-4...")
print("Each camera will show for 3 seconds.")
print("Look for your phone's camera view!")
print("=" * 60 + "\n")

droidcam_index = None

for i in range(5):
    print(f"\n📷 Testing Camera {i}...")
    cap = cv2.VideoCapture(i)
    ret, frame = cap.read()
    
    if ret:
        height, width = frame.shape[:2]
        print(f"   ✅ Works! Resolution: {width}x{height}")
        print(f"   Showing window for 3 seconds...")
        
        # Show the camera feed
        cv2.imshow(f'Camera {i} - Is this DroidCam? (Press D for yes, any key to skip)', frame)
        key = cv2.waitKey(3000)  # Wait 3 seconds or until key press
        
        # If user pressed 'd' or 'D'
        if key == ord('d') or key == ord('D'):
            droidcam_index = i
            print(f"   ✅ You selected Camera {i} as DroidCam!")
            cv2.destroyAllWindows()
            break
        
        cv2.destroyAllWindows()
    else:
        print(f"   ❌ Not available")
    
    cap.release()
    time.sleep(0.5)

print("\n" + "=" * 60)
if droidcam_index is not None:
    print(f"  ✅ DroidCam is Camera {droidcam_index}")
    print("=" * 60)
    print(f"\nUpdate your script:")
    print(f"   CAMERA_INDEX = {droidcam_index}")
else:
    print("  No camera selected")
    print("=" * 60)
    print("\nRun again and press 'D' when you see DroidCam!")
print("=" * 60 + "\n")

