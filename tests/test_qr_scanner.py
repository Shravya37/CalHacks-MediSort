#!/usr/bin/env python

"""
TEST QR CODE SCANNER

This script ONLY tests QR code scanning - no robot, no policies needed!
Use this to verify your QR code system works before recording episodes.

Run this first to make sure QR scanning works!
"""

import json


def scan_qr_code_mock():
    """
    Mock QR scanner - replace this with your actual QR scanning code.
    
    For testing, just asks user to type position number.
    In real system, this would use camera + cv2 to scan actual QR codes.
    
    Returns:
        dict: Patient information from QR code
    """
    print("\n" + "=" * 60)
    print("  QR CODE SCANNER (Mock)")
    print("=" * 60)
    print("In real system, this would scan QR code with camera.")
    print("For now, manually enter the information:")
    print("=" * 60)
    
    position = int(input("\nEnter position number (1-5): "))
    patient_name = input("Enter patient name: ").strip() or f"Patient {position}"
    medication = input("Enter medication name: ").strip() or "Test Medication"
    
    qr_data = {
        "position": position,
        "patient_name": patient_name,
        "medication": medication,
        "room": f"Room {position}",
    }
    
    return qr_data


def scan_qr_code_opencv():
    """
    Real QR scanner using OpenCV and pyzbar.
    
    Uncomment and use this once you have a camera set up.
    
    Install dependencies:
        pip install opencv-python pyzbar
    
    Returns:
        dict: Decoded QR code data
    """
    # Uncomment below to use real QR scanning:
    
    # import cv2
    # from pyzbar import pyzbar
    # 
    # print("\n📷 Starting camera for QR code scanning...")
    # print("Hold QR code up to camera...")
    # 
    # cap = cv2.VideoCapture(0)  # Use camera 0
    # 
    # while True:
    #     ret, frame = cap.read()
    #     if not ret:
    #         continue
    #     
    #     # Detect QR codes
    #     decoded_objects = pyzbar.decode(frame)
    #     
    #     for obj in decoded_objects:
    #         # Found QR code!
    #         qr_data_str = obj.data.decode('utf-8')
    #         print(f"\n✅ QR Code detected: {qr_data_str}")
    #         
    #         # Parse JSON from QR code
    #         qr_data = json.loads(qr_data_str)
    #         
    #         cap.release()
    #         cv2.destroyAllWindows()
    #         return qr_data
    #     
    #     # Show camera feed
    #     cv2.imshow('QR Code Scanner', frame)
    #     
    #     # Press 'q' to quit
    #     if cv2.waitKey(1) & 0xFF == ord('q'):
    #         break
    # 
    # cap.release()
    # cv2.destroyAllWindows()
    # return None
    
    print("⚠️  Real QR scanning not enabled yet!")
    print("Uncomment the code in scan_qr_code_opencv() to enable.")
    return None


# ========================================
# Test QR Scanning
# ========================================

def main():
    print("\n" + "=" * 60)
    print("  QR CODE SCANNER TEST")
    print("=" * 60)
    print("\nThis tests QR code scanning WITHOUT needing robot or policies.")
    print("Use this to verify QR scanning works before recording episodes.")
    print("=" * 60)
    
    # Choose scanner type
    print("\nSelect scanner type:")
    print("1. Mock scanner (keyboard input)")
    print("2. Real scanner (OpenCV + camera)")
    choice = input("\nChoice (1 or 2): ").strip()
    
    try:
        if choice == "2":
            qr_data = scan_qr_code_opencv()
            if qr_data is None:
                print("\n❌ Real scanner not available. Using mock scanner instead.")
                qr_data = scan_qr_code_mock()
        else:
            qr_data = scan_qr_code_mock()
        
        # Display results
        print("\n" + "=" * 60)
        print("  QR CODE DATA DECODED")
        print("=" * 60)
        for key, value in qr_data.items():
            print(f"  {key}: {value}")
        print("=" * 60)
        
        # Verify position
        position = qr_data.get("position")
        if position and 1 <= position <= 5:
            print(f"\n✅ Valid position: {position}")
            print(f"   In real system, this would trigger delivery to Position {position}")
        else:
            print(f"\n⚠️  Invalid position: {position}")
            print("   Position must be between 1 and 5")
        
        # Test multiple scans
        print("\n" + "-" * 60)
        another = input("\nScan another QR code? (y/n): ").strip().lower()
        if another == 'y':
            main()  # Recursively test again
        else:
            print("\n✅ QR code scanning test complete!")
            print("\nNext steps:")
            print("1. If mock scanner works: integrate real QR scanning")
            print("2. Record episodes for each position")
            print("3. Run qr_replay_delivery.py for full system")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

