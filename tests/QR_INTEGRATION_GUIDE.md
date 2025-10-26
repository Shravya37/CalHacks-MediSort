# QR Code Integration Guide

Step-by-step guide to integrate QR code scanning with your medication delivery system.

---

## 🎯 Testing Order

### ✅ **Step 1: Test QR Scanning FIRST** (Do this now!)

```bash
python tests/test_qr_scanner.py
```

**What it does:**
- Tests QR code scanning WITHOUT needing robot or recorded episodes
- Verifies your QR codes can be read
- Shows decoded data

**Use this to:**
- Make sure your QR codes have correct format
- Test camera setup (if using real scanner)
- Verify position numbers are valid (1-5)

### ✅ **Step 2: Record Episodes** (After QR scanning works)

Once QR scanning works, record one episode per position:

```bash
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodem5A7A0186421 \
    --robot.id=follower \
    --teleop.type=so101_leader \
    --teleop.port=/dev/tty.usbmodem5A7A0185961 \
    --teleop.id=leader \
    --dataset.repo_id=tpbailey/position1_recording \
    --dataset.num_episodes=1 \
    --dataset.single_task="Deliver to Position 1" \
    --dataset.video=false
```

Repeat for all 5 positions.

### ✅ **Step 3: Run Full System**

```bash
python tests/qr_replay_delivery.py
```

Now everything works together: QR scanning + robot movement!

---

## 📋 QR Code Format

Your QR codes should contain JSON data:

### **Simple Format (Recommended):**

```json
{
  "position": 1,
  "patient_name": "John Smith",
  "medication": "Aspirin 100mg"
}
```

### **Extended Format:**

```json
{
  "position": 2,
  "patient_name": "Jane Doe",
  "patient_id": "P12345",
  "room": "Room 204",
  "medication": "Metformin 500mg",
  "dosage": "1 tablet",
  "time": "08:00 AM"
}
```

**Key field:**
- `"position"`: Must be integer 1-5 (which delivery location)

---

## 🔧 Setting Up Real QR Scanning

### **Option 1: Using Webcam (Simple)**

**Install dependencies:**
```bash
pip install opencv-python pyzbar
```

**Test camera:**
```python
import cv2

cap = cv2.VideoCapture(0)  # Try 0, 1, 2 for different cameras
ret, frame = cap.read()

if ret:
    print("✅ Camera works!")
    cv2.imshow("Test", frame)
    cv2.waitKey(0)
else:
    print("❌ Camera not found")

cap.release()
cv2.destroyAllWindows()
```

**Scan QR code:**
```python
import cv2
from pyzbar import pyzbar
import json

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    decoded_objects = pyzbar.decode(frame)
    
    for obj in decoded_objects:
        qr_data_str = obj.data.decode('utf-8')
        qr_data = json.loads(qr_data_str)
        print(f"Position: {qr_data['position']}")
        cap.release()
        break
    
    cv2.imshow('QR Scanner', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
```

### **Option 2: Using Existing Robot Camera**

If your SO101 has a camera attached:

```python
from lerobot.robots.so101_follower import SO101Follower, SO101FollowerConfig

robot_config = SO101FollowerConfig(
    port="/dev/tty.usbmodem5A7A0186421",
    id="follower",
    cameras={
        "front": {
            "type": "opencv",
            "index_or_path": 0,
            "width": 640,
            "height": 480,
            "fps": 30
        }
    }
)

robot = SO101Follower(robot_config)
robot.connect(calibrate=False)

# Get image from robot camera
obs = robot.get_observation()
image = obs["front"]  # numpy array

# Scan QR code from this image
from pyzbar import pyzbar
decoded_objects = pyzbar.decode(image)

for obj in decoded_objects:
    qr_data = json.loads(obj.data.decode('utf-8'))
    print(f"Scanned: {qr_data}")

robot.disconnect()
```

### **Option 3: Mobile App Scanner**

Use a mobile app to scan QR codes and send data to your computer:

1. Install QR scanner app on phone
2. Set up simple HTTP server on computer
3. App scans QR, sends JSON to server
4. Python script receives data

---

## 🔗 Integrating QR Scanning into qr_replay_delivery.py

### **Current code (mock):**

```python
def scan_qr_code():
    print("\n🔍 QR Code Scanner")
    position = int(input("Enter position number (1-5): "))
    return {
        "patient_name": f"Patient {position}",
        "medication": "Test Medication",
        "position": position,
    }
```

### **Replace with real scanner:**

```python
def scan_qr_code():
    """Real QR scanner using OpenCV."""
    import cv2
    from pyzbar import pyzbar
    import json
    
    print("\n🔍 QR Code Scanner")
    print("📷 Hold QR code up to camera...")
    
    cap = cv2.VideoCapture(0)
    
    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        
        # Detect QR codes
        decoded_objects = pyzbar.decode(frame)
        
        for obj in decoded_objects:
            # Found QR code!
            qr_data_str = obj.data.decode('utf-8')
            print(f"✅ QR Code detected!")
            
            # Parse JSON
            qr_data = json.loads(qr_data_str)
            
            cap.release()
            cv2.destroyAllWindows()
            return qr_data
        
        # Show camera feed
        cv2.imshow('QR Scanner - Press Q to cancel', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    return None
```

---

## 📱 Creating QR Codes

### **Python Script to Generate QR Codes:**

```python
import qrcode
import json

# Patient 1
patient1_data = {
    "position": 1,
    "patient_name": "John Smith",
    "medication": "Aspirin 100mg",
    "room": "Room 101"
}

# Create QR code
qr = qrcode.QRCode(version=1, box_size=10, border=5)
qr.add_data(json.dumps(patient1_data))
qr.make(fit=True)

# Save as image
img = qr.make_image(fill_color="black", back_color="white")
img.save("patient1_qr.png")

print(f"✅ Created patient1_qr.png")
```

**Install qrcode library:**
```bash
pip install qrcode[pil]
```

### **Generate All 5 QR Codes:**

```python
import qrcode
import json

patients = [
    {"position": 1, "patient_name": "John Smith", "medication": "Aspirin 100mg"},
    {"position": 2, "patient_name": "Jane Doe", "medication": "Metformin 500mg"},
    {"position": 3, "patient_name": "Bob Johnson", "medication": "Lisinopril 10mg"},
    {"position": 4, "patient_name": "Alice Williams", "medication": "Atorvastatin 20mg"},
    {"position": 5, "patient_name": "Charlie Brown", "medication": "Ibuprofen 200mg"},
]

for patient in patients:
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(json.dumps(patient))
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    filename = f"patient{patient['position']}_qr.png"
    img.save(filename)
    print(f"✅ Created {filename}")

print("\n🎉 All QR codes generated!")
```

---

## 🧪 Testing Workflow

### **Complete testing order:**

```
1. Test QR Scanning
   └─ python tests/test_qr_scanner.py
      └─ Works? ✅ → Continue

2. Generate QR Codes
   └─ Create 5 QR code images
      └─ Print them out

3. Test QR Reading with Real Codes
   └─ python tests/test_qr_scanner.py (option 2)
      └─ Scan printed QR codes
      └─ Verify correct data decoded

4. Record Robot Episodes
   └─ One demo per position (5 total)
      └─ Use lerobot-record

5. Run Full System
   └─ python tests/qr_replay_delivery.py
      └─ Scan QR → Robot delivers!
```

---

## 🐛 Troubleshooting

### **Camera not found**
```python
# Try different camera indices
cv2.VideoCapture(0)  # Try 0
cv2.VideoCapture(1)  # Try 1
cv2.VideoCapture(2)  # Try 2

# Or list all cameras (Linux/Mac):
ls /dev/video*
```

### **QR code not detected**
- Make sure QR code is in focus
- Improve lighting
- Make QR code larger
- Use higher quality print/screen

### **JSON parsing error**
```python
# Make sure QR code contains valid JSON
try:
    qr_data = json.loads(qr_string)
except json.JSONDecodeError as e:
    print(f"Invalid JSON: {e}")
```

### **pyzbar not working**
```bash
# macOS
brew install zbar

# Ubuntu
sudo apt-get install libzbar0

# Then reinstall
pip uninstall pyzbar
pip install pyzbar
```

---

## 📊 Summary

| Step | Command | Required? |
|------|---------|-----------|
| 1. Test QR scanning | `python tests/test_qr_scanner.py` | ✅ Do first! |
| 2. Generate QR codes | Python script above | ✅ Yes |
| 3. Record episodes | `lerobot-record` | ✅ Yes |
| 4. Run full system | `python tests/qr_replay_delivery.py` | ✅ Final step |

---

## 🎯 Quick Start

```bash
# 1. TEST QR SCANNING FIRST (no robot needed!)
python tests/test_qr_scanner.py

# 2. If that works, generate QR codes
python generate_qr_codes.py

# 3. Record one episode per position
lerobot-record ... # (5 times)

# 4. Run full system
python tests/qr_replay_delivery.py
```

**Start with step 1 to verify QR scanning works!** 🚀

