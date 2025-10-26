# QR Code Detection Guide

## Overview
This guide explains how to use QR code detection with your SO101 robot arm.

## Installation

### Required Packages

1. **OpenCV** (already installed with lerobot)
2. **pyzbar** (recommended for better QR detection)

```bash
pip install pyzbar
```

### Optional: System dependencies for pyzbar

**macOS:**
```bash
brew install zbar
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install libzbar0
```

## Scripts Provided

### 1. `qr_code_detection.py` - Basic QR Detection
Simple QR code detection and decoding from camera feed.

**Features:**
- Real-time QR code detection
- Displays QR code data
- Shows position and bounding box
- Keeps history of detected codes

**Usage:**
```bash
cd tests
python qr_code_detection.py
```

**Controls:**
- `q` - Quit
- `h` - Show detection history
- `c` - Clear history

---

### 2. `qr_robot_control.py` - QR-Controlled Robot
Control your SO101 robot using QR codes.

**Features:**
- Detects QR codes and triggers robot actions
- Predefined actions for common commands
- Cooldown timer to prevent rapid actions
- Works in demo mode without robot

**Supported QR Codes:**
- `HOME` - Move to home position
- `OPEN` - Open gripper
- `CLOSE` - Close gripper
- `UP` - Move up
- `DOWN` - Move down
- `LEFT` - Move left
- `RIGHT` - Move right
- `WAVE` - Wave gesture
- `RESET` - Reset to home

**Usage (Demo Mode):**
```bash
cd tests
python qr_robot_control.py
```

**Usage (With Robot):**
Edit the script and uncomment the robot initialization:
```python
controller = QRRobotController(
    robot_port="/dev/tty.usbmodem5A460814411",  # Your robot port
    use_robot=True
)
```

---

## Creating QR Codes

### Online QR Code Generators
1. **QR Code Generator** - https://www.qr-code-generator.com/
2. **QR Code Monkey** - https://www.qrcode-monkey.com/
3. **Free QR Code Generator** - https://www.the-qrcode-generator.com/

### Using Python
```python
import qrcode

# Create QR code
qr = qrcode.QRCode(version=1, box_size=10, border=5)
qr.add_data('HOME')
qr.make(fit=True)

# Save as image
img = qr.make_image(fill_color="black", back_color="white")
img.save("qr_home.png")
```

Install qrcode:
```bash
pip install qrcode[pil]
```

---

## Tips for Better Detection

### 1. **Lighting**
- Use good, even lighting
- Avoid shadows on the QR code
- Avoid glare or reflections

### 2. **QR Code Size**
- Print QR codes at least 2x2 inches (5x5 cm)
- Larger codes are easier to detect from distance
- Use high contrast (black on white)

### 3. **Camera Position**
- Hold QR code flat and facing camera
- Keep QR code within camera frame
- Avoid tilting at extreme angles
- Distance: 6-24 inches (15-60 cm) from camera

### 4. **QR Code Quality**
- Print on flat, non-reflective paper
- Ensure high print quality (no smudges)
- Keep QR codes clean and undamaged
- Use simple text data (shorter is better)

---

## Troubleshooting

### QR Code Not Detected

**Problem:** Camera doesn't detect QR code

**Solutions:**
1. Install pyzbar for better detection:
   ```bash
   pip install pyzbar
   ```
2. Improve lighting conditions
3. Move QR code closer to camera
4. Ensure QR code is flat and facing camera
5. Try a larger QR code

### Robot Not Responding

**Problem:** QR code detected but robot doesn't move

**Solutions:**
1. Check robot is connected:
   ```bash
   lerobot-find-port
   ```
2. Verify robot port in script
3. Uncomment robot initialization code
4. Check cooldown timer (wait 2 seconds between actions)
5. Ensure robot is calibrated

### Camera Not Found

**Problem:** "Failed to read frame from camera"

**Solutions:**
1. Check camera is connected
2. Try different camera index (0, 1, 2):
   ```python
   detector = QRCodeDetector(camera_index=1)
   ```
3. Close other applications using camera
4. Check camera permissions (macOS/Linux)

---

## Advanced Usage

### Custom Actions

Add your own QR code actions by editing `qr_robot_control.py`:

```python
def action_custom(self):
    """Your custom action."""
    print("ACTION: Custom action")
    if self.robot_connected:
        custom_pos = {
            'shoulder_pan.pos': 45.0,
            'shoulder_lift.pos': -20.0,
            'elbow_flex.pos': 70.0,
            'wrist_flex.pos': -35.0,
            'wrist_roll.pos': 0.0,
            'gripper.pos': 50.0
        }
        self.robot.send_action(custom_pos)

# Add to qr_actions dictionary
self.qr_actions = {
    # ... existing actions ...
    'CUSTOM': self.action_custom,
}
```

### Adjust Cooldown Timer

Change the delay between actions:
```python
self.action_cooldown = 1.0  # 1 second instead of 2
```

### Multiple Camera Support

Use different cameras:
```python
# Front camera
detector1 = QRCodeDetector(camera_index=0)

# External USB camera
detector2 = QRCodeDetector(camera_index=1)
```

---

## Example Workflow

1. **Generate QR codes** for actions (HOME, OPEN, CLOSE, etc.)
2. **Print QR codes** on paper (2x2 inches minimum)
3. **Run detection script** to test:
   ```bash
   python qr_code_detection.py
   ```
4. **Test robot control** in demo mode:
   ```bash
   python qr_robot_control.py
   ```
5. **Connect robot** and update script with robot port
6. **Run with robot** and show QR codes to camera

---

## Safety Notes

⚠️ **Important Safety Guidelines:**

1. **Always supervise** the robot when using QR control
2. **Keep workspace clear** of obstacles
3. **Use cooldown timer** to prevent rapid movements
4. **Test in demo mode** first
5. **Have emergency stop** ready (press 'q' to quit)
6. **Start with slow movements** and small ranges
7. **Calibrate robot** before use

---

## Resources

- **LeRobot Documentation**: https://huggingface.co/docs/lerobot
- **OpenCV QR Detection**: https://docs.opencv.org/4.x/de/dc3/classcv_1_1QRCodeDetector.html
- **pyzbar Documentation**: https://pypi.org/project/pyzbar/
- **QR Code Specification**: https://www.qrcode.com/en/about/

---

## Support

If you encounter issues:
1. Check this guide's troubleshooting section
2. Review the script comments
3. Test with simple QR codes first
4. Verify all dependencies are installed
5. Check camera and robot connections



