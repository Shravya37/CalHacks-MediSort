#!/usr/bin/env python3
"""
Patient QR Code Scanner - JSON Format
Scans QR codes containing medication information in JSON format and extracts patient field.

Expected JSON formats:
- 4 fields: {"medication": "...", "patient": "...", "dosage": "...", "time": "..."}
- 2 fields: {"medication": "...", "patient": "..."}

Only the "patient" field is extracted and displayed.
"""

import cv2
import json
import time
from typing import Optional, Dict
from datetime import datetime

try:
    from pyzbar import pyzbar
    PYZBAR_AVAILABLE = True
except ImportError:
    PYZBAR_AVAILABLE = False
    print("WARNING: pyzbar not installed. Using OpenCV detector (less reliable)")
    print("Install with: pip install pyzbar\n")


class PatientQRScanner:
    """Scanner for patient medication QR codes in JSON format."""
    
    def __init__(self, camera_index: int = 0):
        """Initialize scanner."""
        self.cap = cv2.VideoCapture(camera_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        # OpenCV detector as fallback
        self.cv_detector = cv2.QRCodeDetector()
        
        # Scanning state
        self.last_scanned_patient = None
        self.last_patient_info = None  # Keep last patient info for display
        self.last_scan_time = 0
        self.scan_cooldown = 2.0  # seconds between scans
        self.display_duration = 5.0  # How long to show patient info on screen
        
        # History
        self.scan_history = []
        self.max_history = 100
        
    def detect_qr_code(self, frame) -> Optional[str]:
        """Detect and decode QR code, return raw data."""
        if PYZBAR_AVAILABLE:
            decoded = pyzbar.decode(frame)
            if decoded:
                return decoded[0].data.decode('utf-8')
        else:
            data, _, _ = self.cv_detector.detectAndDecode(frame)
            if data:
                return data
        return None
    
    def extract_patient_from_json(self, qr_data: str) -> Optional[Dict]:
        """
        Extract patient field from JSON QR code.
        
        Returns dict with:
        - patient: extracted patient name/ID
        - full_data: complete parsed JSON (optional, for reference)
        - raw_data: original QR string
        - timestamp: scan time
        """
        try:
            # Parse JSON
            data = json.loads(qr_data)
            
            # Extract patient field (case-insensitive)
            patient = None
            for key in data.keys():
                if key.lower() == 'patient':
                    patient = data[key]
                    break
            
            if patient:
                return {
                    'patient': patient,
                    'full_data': data,
                    'raw_data': qr_data,
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'field_count': len(data)
                }
            else:
                print("⚠ JSON parsed but no 'patient' field found")
                print(f"  Available fields: {list(data.keys())}")
                return None
                
        except json.JSONDecodeError as e:
            print(f"⚠ Invalid JSON format: {e}")
            print(f"  Raw data: {qr_data[:100]}")
            return None
        except Exception as e:
            print(f"⚠ Error parsing QR code: {e}")
            return None
    
    def can_scan(self) -> bool:
        """Check if enough time has passed since last scan."""
        current_time = time.time()
        if current_time - self.last_scan_time >= self.scan_cooldown:
            return True
        return False
    
    def add_to_history(self, scan_data: Dict):
        """Add scan to history."""
        self.scan_history.append(scan_data)
        if len(self.scan_history) > self.max_history:
            self.scan_history.pop(0)
    
    def draw_scan_result(self, frame, patient_info: Dict = None, qr_detected: bool = False):
        """Draw scan result on frame."""
        display_frame = frame.copy()
        
        # Check if we should display the last patient info
        time_since_scan = time.time() - self.last_scan_time
        show_patient_info = None
        
        if patient_info:
            show_patient_info = patient_info
        elif self.last_patient_info and time_since_scan < self.display_duration:
            # Show last scanned patient for display_duration seconds
            show_patient_info = self.last_patient_info
        
        # Draw status bar at top
        cv2.rectangle(display_frame, (0, 0), (640, 100), (40, 40, 40), -1)
        
        if show_patient_info:
            # Successfully extracted patient
            cv2.putText(display_frame, "PATIENT SCANNED", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            
            # Show patient name
            patient_name = show_patient_info['patient']
            cv2.putText(display_frame, f"Patient: {patient_name}", 
                       (10, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Show field count
            field_count = show_patient_info['field_count']
            cv2.putText(display_frame, f"Fields: {field_count}", 
                       (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            
            # Draw large patient name in center
            # Calculate text size for centering
            text_size = cv2.getTextSize(patient_name, cv2.FONT_HERSHEY_SIMPLEX, 2.0, 3)[0]
            text_x = (640 - text_size[0]) // 2
            text_y = 240
            
            # Draw background rectangle
            padding = 20
            cv2.rectangle(display_frame, 
                         (text_x - padding, text_y - text_size[1] - padding),
                         (text_x + text_size[0] + padding, text_y + padding),
                         (0, 200, 0), -1)
            
            # Draw patient name
            cv2.putText(display_frame, patient_name, 
                       (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 2.0, (255, 255, 255), 3,
                       cv2.LINE_AA)
            
        elif qr_detected:
            # QR detected but couldn't extract patient
            cv2.putText(display_frame, "QR DETECTED - ERROR", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)
            cv2.putText(display_frame, "Invalid JSON or missing 'patient' field", 
                       (10, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 165, 255), 1)
        else:
            # No QR detected
            cv2.putText(display_frame, "READY TO SCAN", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            cv2.putText(display_frame, "Show QR code to camera", 
                       (10, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
            cv2.putText(display_frame, "JSON format: {\"patient\": \"...\"}", 
                       (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 150, 150), 1)
        
        # Draw cooldown timer if active
        time_since_scan = time.time() - self.last_scan_time
        if time_since_scan < self.scan_cooldown:
            remaining = self.scan_cooldown - time_since_scan
            cooldown_text = f"Wait: {remaining:.1f}s"
            cv2.putText(display_frame, cooldown_text, 
                       (500, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        
        # Draw scan count at bottom
        cv2.putText(display_frame, f"Total Scans: {len(self.scan_history)}", 
                   (10, 470), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        # Draw detection method
        method = "pyzbar" if PYZBAR_AVAILABLE else "opencv"
        cv2.putText(display_frame, f"Detector: {method}", 
                   (500, 470), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 150, 150), 1)
        
        return display_frame
    
    def print_scan_result(self, patient_info: Dict):
        """Print scan result to console."""
        print("\n" + "=" * 70)
        print("✓ PATIENT SCANNED")
        print("=" * 70)
        print(f"Patient:      {patient_info['patient']}")
        print(f"Time:         {patient_info['timestamp']}")
        print(f"Field Count:  {patient_info['field_count']}")
        print(f"\nFull Data:")
        for key, value in patient_info['full_data'].items():
            print(f"  {key}: {value}")
        print("=" * 70 + "\n")
    
    def export_history(self, filename: str = "patient_scan_history.txt"):
        """Export scan history to file."""
        try:
            with open(filename, 'w') as f:
                f.write("Patient QR Scan History\n")
                f.write("=" * 70 + "\n\n")
                for i, scan in enumerate(self.scan_history, 1):
                    f.write(f"Scan #{i}\n")
                    f.write(f"Patient:   {scan['patient']}\n")
                    f.write(f"Time:      {scan['timestamp']}\n")
                    f.write(f"Fields:    {scan['field_count']}\n")
                    f.write(f"Full Data: {json.dumps(scan['full_data'], indent=2)}\n")
                    f.write("-" * 70 + "\n\n")
            print(f"✓ History exported to {filename}")
            return True
        except Exception as e:
            print(f"✗ Failed to export history: {e}")
            return False
    
    def export_history_csv(self, filename: str = "patient_scan_history.csv"):
        """Export scan history to CSV file."""
        try:
            with open(filename, 'w') as f:
                # Write header
                f.write("Scan #,Patient,Timestamp,Field Count\n")
                
                # Write data
                for i, scan in enumerate(self.scan_history, 1):
                    f.write(f"{i},{scan['patient']},{scan['timestamp']},{scan['field_count']}\n")
            
            print(f"✓ History exported to {filename}")
            return True
        except Exception as e:
            print(f"✗ Failed to export CSV: {e}")
            return False
    
    def run(self):
        """Main scanning loop."""
        print("Patient QR Code Scanner - JSON Format")
        print("=" * 70)
        print("Expected JSON format:")
        print("  4 fields: {\"medication\": \"...\", \"patient\": \"...\", \"dosage\": \"...\", \"time\": \"...\"}")
        print("  2 fields: {\"medication\": \"...\", \"patient\": \"...\"}")
        print("\nOnly the 'patient' field will be extracted and displayed.")
        print("\nControls:")
        print("  'q' - Quit")
        print("  'h' - Show history")
        print("  'e' - Export history to text file")
        print("  'c' - Export history to CSV file")
        print("  'x' - Clear history")
        print("=" * 70 + "\n")
        
        if not PYZBAR_AVAILABLE:
            print("⚠ Using OpenCV detector (less reliable)")
            print("  For better results: pip install pyzbar\n")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("Failed to read frame")
                break
            
            # Detect QR code
            qr_data = self.detect_qr_code(frame)
            
            patient_info = None
            qr_detected = False
            
            if qr_data:
                qr_detected = True
                
                # Try to extract patient from JSON
                patient_info = self.extract_patient_from_json(qr_data)
                
                # If successful and cooldown passed, record it
                if patient_info and self.can_scan():
                    self.last_scanned_patient = patient_info['patient']
                    self.last_patient_info = patient_info  # Save for display
                    self.last_scan_time = time.time()
                    self.add_to_history(patient_info)
                    self.print_scan_result(patient_info)
            
            # Draw result
            display_frame = self.draw_scan_result(frame, patient_info, qr_detected)
            
            # Show frame
            cv2.imshow('Patient QR Scanner', display_frame)
            
            # Handle keys
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("\nQuitting...")
                break
            elif key == ord('h'):
                print("\n" + "=" * 70)
                print("SCAN HISTORY")
                print("=" * 70)
                if self.scan_history:
                    for i, scan in enumerate(self.scan_history, 1):
                        print(f"{i}. {scan['patient']} - {scan['timestamp']}")
                else:
                    print("No scans yet")
                print("=" * 70 + "\n")
            elif key == ord('e'):
                self.export_history()
            elif key == ord('c'):
                self.export_history_csv()
            elif key == ord('x'):
                self.scan_history.clear()
                print("\n✓ History cleared\n")
        
        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()
        
        # Final summary
        print("\n" + "=" * 70)
        print("SCAN SUMMARY")
        print("=" * 70)
        print(f"Total scans: {len(self.scan_history)}")
        if self.scan_history:
            print("\nPatients scanned:")
            unique_patients = set()
            for i, scan in enumerate(self.scan_history, 1):
                print(f"  {i}. {scan['patient']} - {scan['timestamp']}")
                unique_patients.add(scan['patient'])
            print(f"\nUnique patients: {len(unique_patients)}")
        print("=" * 70)


# Main execution
if __name__ == "__main__":
    scanner = PatientQRScanner(camera_index=0)
    scanner.run()



