#!/usr/bin/env python3
"""
Patient QR Code Scanner
Scans QR codes containing medication information and extracts patient field.

Supports multiple data formats:
- JSON: {"medication": "...", "patient": "...", "dosage": "...", "time": "..."}
- Comma-separated: Medication,Patient,Dosage,Time
- Pipe-separated: Medication|Patient|Dosage|Time
- Key-value pairs: medication=X;patient=Y;dosage=Z;time=W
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
    """Scanner for patient medication QR codes."""
    
    def __init__(self, camera_index: int = 0):
        """Initialize scanner."""
        self.cap = cv2.VideoCapture(camera_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        # OpenCV detector as fallback
        self.cv_detector = cv2.QRCodeDetector()
        
        # Scanning state
        self.last_scanned_patient = None
        self.last_scan_time = 0
        self.scan_cooldown = 3.0  # seconds between scans
        
        # History
        self.scan_history = []
        self.max_history = 50
        
        # Field names (case-insensitive)
        self.patient_field_names = ['patient', 'patient_name', 'name', 'patient_id']
        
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
    
    def extract_patient_from_json(self, data: str) -> Optional[str]:
        """Extract patient from JSON format."""
        try:
            parsed = json.loads(data)
            # Try different possible field names
            for field_name in self.patient_field_names:
                if field_name in parsed:
                    return parsed[field_name]
                # Try case-insensitive
                for key in parsed.keys():
                    if key.lower() == field_name:
                        return parsed[key]
            return None
        except (json.JSONDecodeError, TypeError):
            return None
    
    def extract_patient_from_csv(self, data: str, delimiter: str = ',') -> Optional[str]:
        """Extract patient from comma/pipe-separated format."""
        try:
            parts = data.split(delimiter)
            # Assume order: Medication, Patient, Dosage, Time
            if len(parts) == 4:
                return parts[1].strip()  # Patient is 2nd field
            elif len(parts) == 2:
                # If only 2 fields, assume: Medication, Patient
                return parts[1].strip()
            return None
        except:
            return None
    
    def extract_patient_from_keyvalue(self, data: str) -> Optional[str]:
        """Extract patient from key=value format."""
        try:
            # Split by semicolon or ampersand
            pairs = data.replace('&', ';').split(';')
            for pair in pairs:
                if '=' in pair:
                    key, value = pair.split('=', 1)
                    key = key.strip().lower()
                    if key in self.patient_field_names:
                        return value.strip()
            return None
        except:
            return None
    
    def extract_patient(self, qr_data: str) -> Optional[Dict]:
        """
        Extract patient information from QR code data.
        Tries multiple formats automatically.
        
        Returns dict with:
        - patient: extracted patient name/ID
        - format: detected format
        - raw_data: original QR data
        """
        if not qr_data:
            return None
        
        patient = None
        detected_format = None
        
        # Try JSON format first
        patient = self.extract_patient_from_json(qr_data)
        if patient:
            detected_format = "JSON"
        
        # Try comma-separated
        if not patient:
            patient = self.extract_patient_from_csv(qr_data, ',')
            if patient:
                detected_format = "CSV (comma)"
        
        # Try pipe-separated
        if not patient:
            patient = self.extract_patient_from_csv(qr_data, '|')
            if patient:
                detected_format = "CSV (pipe)"
        
        # Try key-value format
        if not patient:
            patient = self.extract_patient_from_keyvalue(qr_data)
            if patient:
                detected_format = "Key-Value"
        
        if patient:
            return {
                'patient': patient,
                'format': detected_format,
                'raw_data': qr_data,
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
        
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
        
        # Draw status bar at top
        cv2.rectangle(display_frame, (0, 0), (640, 80), (0, 0, 0), -1)
        
        if patient_info:
            # Successfully extracted patient
            cv2.putText(display_frame, "PATIENT DETECTED", 
                       (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(display_frame, f"Name: {patient_info['patient']}", 
                       (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            # Draw large patient name in center
            cv2.putText(display_frame, patient_info['patient'], 
                       (320, 240), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3,
                       cv2.LINE_AA)
            
        elif qr_detected:
            # QR detected but couldn't extract patient
            cv2.putText(display_frame, "QR DETECTED - Invalid Format", 
                       (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)
            cv2.putText(display_frame, "Cannot extract patient field", 
                       (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 165, 255), 1)
        else:
            # No QR detected
            cv2.putText(display_frame, "READY TO SCAN", 
                       (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(display_frame, "Show QR code to camera", 
                       (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
        # Draw cooldown timer if active
        time_since_scan = time.time() - self.last_scan_time
        if time_since_scan < self.scan_cooldown:
            remaining = self.scan_cooldown - time_since_scan
            cv2.putText(display_frame, f"Cooldown: {remaining:.1f}s", 
                       (450, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        
        # Draw scan count
        cv2.putText(display_frame, f"Scans: {len(self.scan_history)}", 
                   (10, 470), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return display_frame
    
    def print_scan_result(self, patient_info: Dict):
        """Print scan result to console."""
        print("\n" + "=" * 60)
        print("✓ PATIENT SCANNED")
        print("=" * 60)
        print(f"Patient:   {patient_info['patient']}")
        print(f"Format:    {patient_info['format']}")
        print(f"Time:      {patient_info['timestamp']}")
        print(f"Raw Data:  {patient_info['raw_data'][:50]}...")
        print("=" * 60 + "\n")
    
    def export_history(self, filename: str = "scan_history.txt"):
        """Export scan history to file."""
        try:
            with open(filename, 'w') as f:
                f.write("Patient QR Scan History\n")
                f.write("=" * 60 + "\n\n")
                for i, scan in enumerate(self.scan_history, 1):
                    f.write(f"Scan #{i}\n")
                    f.write(f"Patient:   {scan['patient']}\n")
                    f.write(f"Format:    {scan['format']}\n")
                    f.write(f"Time:      {scan['timestamp']}\n")
                    f.write(f"Raw Data:  {scan['raw_data']}\n")
                    f.write("-" * 60 + "\n\n")
            print(f"✓ History exported to {filename}")
        except Exception as e:
            print(f"✗ Failed to export history: {e}")
    
    def run(self):
        """Main scanning loop."""
        print("Patient QR Code Scanner")
        print("=" * 60)
        print("Supported formats:")
        print("  - JSON: {\"patient\": \"John Doe\", ...}")
        print("  - CSV:  Medication,Patient,Dosage,Time")
        print("  - Pipe: Medication|Patient|Dosage|Time")
        print("  - KV:   medication=X;patient=Y;dosage=Z;time=W")
        print("\nControls:")
        print("  'q' - Quit")
        print("  'h' - Show history")
        print("  'e' - Export history to file")
        print("  'c' - Clear history")
        print("=" * 60 + "\n")
        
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
                
                # Try to extract patient
                patient_info = self.extract_patient(qr_data)
                
                # If successful and cooldown passed, record it
                if patient_info and self.can_scan():
                    self.last_scanned_patient = patient_info['patient']
                    self.last_scan_time = time.time()
                    self.add_to_history(patient_info)
                    self.print_scan_result(patient_info)
                elif not patient_info:
                    # QR detected but couldn't extract patient
                    if self.can_scan():
                        print(f"⚠ QR detected but cannot extract patient field")
                        print(f"  Raw data: {qr_data[:100]}")
                        self.last_scan_time = time.time()
            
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
                print("\n" + "=" * 60)
                print("SCAN HISTORY")
                print("=" * 60)
                if self.scan_history:
                    for i, scan in enumerate(self.scan_history, 1):
                        print(f"{i}. {scan['patient']} - {scan['timestamp']}")
                else:
                    print("No scans yet")
                print("=" * 60 + "\n")
            elif key == ord('e'):
                self.export_history()
            elif key == ord('c'):
                self.scan_history.clear()
                print("\n✓ History cleared\n")
        
        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()
        
        # Final summary
        print("\n" + "=" * 60)
        print("SCAN SUMMARY")
        print("=" * 60)
        print(f"Total scans: {len(self.scan_history)}")
        if self.scan_history:
            print("\nPatients scanned:")
            for i, scan in enumerate(self.scan_history, 1):
                print(f"  {i}. {scan['patient']}")
        print("=" * 60)


# Main execution
if __name__ == "__main__":
    scanner = PatientQRScanner(camera_index=0)
    scanner.run()



