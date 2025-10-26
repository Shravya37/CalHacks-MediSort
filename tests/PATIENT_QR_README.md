# Patient QR Code Scanner

Extract patient information from medication QR codes in JSON format.

## Quick Start

### 1. Install Dependencies

```bash
# Install QR detection (required)
pip install pyzbar

# Install QR generation (optional, for creating test QR codes)
pip install qrcode[pil]

# macOS: Install system library
brew install zbar
```

### 2. Generate Test QR Codes

```bash
cd tests
python generate_patient_qr.py
```

This creates sample QR codes in `patient_qr_codes/` directory.

### 3. Run Scanner

```bash
python patient_qr_json_scanner.py
```

Show a QR code to your camera. Only the **patient** field will be extracted and displayed.

## JSON Format

The scanner expects QR codes with JSON data:

### 4 Fields (Full Format)
```json
{
  "medication": "Aspirin",
  "patient": "John Smith",
  "dosage": "100mg",
  "time": "08:00"
}
```

### 2 Fields (Minimal Format)
```json
{
  "medication": "Aspirin",
  "patient": "John Smith"
}
```

**Only the `"patient"` field is extracted.**

## Features

### Scanner Features
- ✓ Extracts only patient field from JSON
- ✓ Works with 2 or 4 field formats
- ✓ Large on-screen display of patient name
- ✓ Scan history tracking
- ✓ Export to text or CSV
- ✓ Cooldown timer (2 seconds between scans)
- ✓ Console logging of all scans

### Display
- **Green**: Patient successfully scanned
- **Orange**: QR detected but invalid format
- **White**: Ready to scan

## Controls

| Key | Action |
|-----|--------|
| `q` | Quit scanner |
| `h` | Show scan history |
| `e` | Export history to text file |
| `c` | Export history to CSV file |
| `x` | Clear history |

## Usage Examples

### Example 1: Basic Scanning

```bash
# Start scanner
python patient_qr_json_scanner.py

# Show QR code to camera
# Patient name will be displayed on screen and in console
```

### Example 2: Generate Test QR Codes

```bash
# Generate all sample codes
python generate_patient_qr.py

# Generate custom 2-field code
python generate_patient_qr.py "John Doe" "Aspirin"

# Generate custom 4-field code
python generate_patient_qr.py "Jane Smith" "Metformin" "500mg" "08:00"
```

### Example 3: Export Scan History

```bash
# Run scanner
python patient_qr_json_scanner.py

# Scan multiple QR codes
# Press 'e' to export to text file
# Press 'c' to export to CSV file
```

## Output Files

### Text Export (`patient_scan_history.txt`)
```
Patient QR Scan History
======================================================================

Scan #1
Patient:   John Smith
Time:      2025-10-26 14:30:15
Fields:    4
Full Data: {
  "medication": "Aspirin",
  "patient": "John Smith",
  "dosage": "100mg",
  "time": "08:00"
}
----------------------------------------------------------------------
```

### CSV Export (`patient_scan_history.csv`)
```
Scan #,Patient,Timestamp,Field Count
1,John Smith,2025-10-26 14:30:15,4
2,Jane Doe,2025-10-26 14:30:45,4
3,Bob Johnson,2025-10-26 14:31:10,2
```

## Console Output

When a patient is scanned:

```
======================================================================
✓ PATIENT SCANNED
======================================================================
Patient:      John Smith
Time:         2025-10-26 14:30:15
Field Count:  4

Full Data:
  medication: Aspirin
  patient: John Smith
  dosage: 100mg
  time: 08:00
======================================================================
```

## Troubleshooting

### QR Code Not Detected

**Problem:** Camera doesn't detect QR code

**Solutions:**
1. Install pyzbar: `pip install pyzbar`
2. Improve lighting
3. Hold QR code flat and facing camera
4. Move closer (6-12 inches from camera)
5. Print QR code larger (at least 2x2 inches)

### "Invalid JSON format"

**Problem:** QR detected but shows invalid JSON error

**Solutions:**
1. Verify QR code contains valid JSON
2. Check that JSON has proper quotes: `"patient"` not `'patient'`
3. Ensure no extra characters or line breaks
4. Test with sample QR codes first

### "No 'patient' field found"

**Problem:** JSON parsed but patient not extracted

**Solutions:**
1. Verify JSON has `"patient"` field (case-insensitive)
2. Check spelling: `"patient"` not `"paitent"` or `"patients"`
3. View available fields in console output
4. Test with sample QR codes

### Camera Not Working

**Problem:** "Failed to read frame"

**Solutions:**
1. Check camera is connected
2. Close other apps using camera
3. Try different camera index:
   ```python
   scanner = PatientQRScanner(camera_index=1)  # Try 0, 1, 2
   ```
4. Check camera permissions (macOS/Linux)

## Tips for Best Results

### QR Code Quality
- Print at least 2x2 inches (5x5 cm)
- Use high-quality printer
- Black on white, high contrast
- Keep codes flat and clean

### Camera Setup
- Good, even lighting
- No shadows on QR code
- Distance: 6-12 inches from camera
- Hold QR code steady

### Scanning
- Wait for cooldown timer (2 seconds)
- One QR code at a time
- Keep QR code centered in frame

## Integration with Robot

To use with SO101 robot for automated medication delivery:

```python
from patient_qr_json_scanner import PatientQRScanner
from lerobot.robots.so101_follower import SO101Follower

# Scan patient QR code
scanner = PatientQRScanner()
patient_info = scanner.extract_patient_from_json(qr_data)

if patient_info:
    patient_name = patient_info['patient']
    print(f"Delivering medication to: {patient_name}")
    
    # Robot picks up medication and delivers
    # robot.deliver_to_patient(patient_name)
```

## Files

| File | Description |
|------|-------------|
| `patient_qr_json_scanner.py` | Main scanner script |
| `generate_patient_qr.py` | Generate test QR codes |
| `PATIENT_QR_README.md` | This file |

## Advanced Usage

### Adjust Cooldown Timer

Edit `patient_qr_json_scanner.py`:

```python
self.scan_cooldown = 1.0  # 1 second instead of 2
```

### Change Camera

```python
scanner = PatientQRScanner(camera_index=1)  # Use external camera
```

### Custom Field Names

If your JSON uses different field names:

```python
# In extract_patient_from_json method
for key in data.keys():
    if key.lower() in ['patient', 'patient_name', 'name', 'patient_id']:
        patient = data[key]
        break
```

## Safety Notes

⚠️ **Important:**
- This is a demonstration tool
- Verify patient information before medication delivery
- Always have manual verification process
- Keep scan logs for audit trail
- Comply with medical data privacy regulations (HIPAA, etc.)

## Support

For issues:
1. Check troubleshooting section above
2. Verify JSON format with online validator
3. Test with sample QR codes first
4. Check camera and lighting conditions

## License

Part of the LeRobot project - Apache 2.0 License



