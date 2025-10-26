#!/usr/bin/env python3
"""
Simple QR code scanner test using DroidCam (Camera 1)
Uses OpenCV's built-in QR detector - no zbar needed!
"""
import cv2

def test_qr_scanner():
    # Use OpenCV's built-in QR code detector
    qr_detector = cv2.QRCodeDetector()
    cap = cv2.VideoCapture(1)  # DroidCam
    
    if not cap.isOpened():
        print("❌ Error: Cannot open camera 1 (DroidCam)")
        return
    
    print("\n📷 Hold QR code to phone camera...")
    print("Press Q to quit\n")
    
    while True:
        ret, frame = cap.read()
        if ret:
            # Detect and decode QR code
            data, bbox, _ = qr_detector.detectAndDecode(frame)
            
            if data:
                print(f"✅ QR Detected: {data}")
                break
            
            cv2.imshow('QR Test (Press Q to quit)', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("Exiting...")
            break
    
    cap.release()
    cv2.destroyAllWindows()
    print("Done!")

if __name__ == "__main__":
    test_qr_scanner()
