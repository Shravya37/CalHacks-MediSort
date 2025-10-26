# QR Code Detection for SO101 Robot

This directory contains scripts for QR code detection and robot control using QR codes.

## Quick Start

### 1. Install Dependencies

```bash
# Install QR code detection library (recommended)
pip install pyzbar

# Install QR code generation library (optional, for creating QR codes)
pip install qrcode[pil]

# macOS: Install zbar system library
brew install zbar

# Linux: Install zbar system library
sudo apt-get install libzbar0
```

### 2. Test QR Detection

```bash
cd tests
python qr_code_detection.py
```

Show a QR code to your camera to test detection.

### 3. Generate QR Codes

```bash
python generate_qr_codes.py
```

This creates a `qr_codes/` directory with printable QR codes for robot control.

### 4. Control Robot with QR Codes

```bash
# Demo mode (no robot)
python qr_robot_control.py

# With robot (edit script first to add your robot port)
python qr_robot_control.py
```

## Files

### Scripts

| File | Description |
|------|-------------|
| `qr_code_detection.py` | Basic QR code detection and decoding |
| `qr_robot_control.py` | Control SO101 robot using QR codes |
| `generate_qr_codes.py` | Generate QR code images for printing |
| `color_detection.py` | Color-based object detection |

### Documentation

| File | Description |
|------|-------------|
| `QR_CODE_GUIDE.md` | Complete guide for QR code detection |
| `README_QR_DETECTION.md` | This file |

## Supported QR Commands

When using `qr_robot_control.py`, these QR codes trigger robot actions:

- **HOME** - Move to home position
- **OPEN** - Open gripper
- **CLOSE** - Close gripper  
- **UP** - Move up
- **DOWN** - Move down
- **LEFT** - Move left
- **RIGHT** - Move right
- **WAVE** - Wave gesture
- **RESET** - Reset to home

## Usage Examples

### Example 1: Basic QR Detection

```bash
# Start detection
python qr_code_detection.py

# Controls:
# - Show QR code to camera
# - Press 'h' to see history
# - Press 'c' to clear history
# - Press 'q' to quit
```

### Example 2: Generate Custom QR Code

```python
python generate_qr_codes.py "HELLO" "Hello World" "my_qr.png"
```

### Example 3: Robot Control (Demo Mode)

```bash
# Run without robot connected
python qr_robot_control.py

# Show QR codes to camera
# Actions will be printed but robot won't move
```

### Example 4: Robot Control (With Robot)

Edit `qr_robot_control.py`:

```python
# Uncomment and update:
controller = QRRobotController(
    robot_port="/dev/tty.usbmodem5A460814411",  # Your port
    use_robot=True
)
```

Then run:
```bash
python qr_robot_control.py
```

## Detection Methods

The scripts support two QR detection methods:

### 1. pyzbar (Recommended)
- More reliable
- Faster detection
- Better with various QR sizes
- Requires system library (zbar)

### 2. OpenCV (Fallback)
- Built into OpenCV
- No extra dependencies
- Less reliable
- Used automatically if pyzbar not available

## Tips for Best Results

### QR Code Quality
- Print at least 2x2 inches (5x5 cm)
- Use high contrast (black on white)
- Keep codes clean and flat
- Avoid reflective surfaces

### Camera Setup
- Good, even lighting
- No shadows on QR code
- Distance: 6-24 inches from camera
- Keep QR code flat and facing camera

### Robot Safety
- Always supervise robot
- Test in demo mode first
- Keep workspace clear
- Use emergency stop (press 'q')

## Troubleshooting

### "pyzbar not installed"
```bash
pip install pyzbar
brew install zbar  # macOS
```

### "Failed to read frame"
- Check camera is connected
- Try different camera index (0, 1, 2)
- Close other apps using camera

### QR code not detected
- Install pyzbar for better detection
- Improve lighting
- Move QR code closer
- Ensure code is flat and facing camera

### Robot not responding
- Check robot connection: `lerobot-find-port`
- Verify robot port in script
- Uncomment robot initialization code
- Wait for cooldown timer (2 seconds)

## Advanced Usage

### Add Custom Actions

Edit `qr_robot_control.py`:

```python
def action_my_custom(self):
    """My custom action."""
    print("ACTION: My custom action")
    if self.robot_connected:
        # Your robot commands here
        pass

# Add to actions dictionary
self.qr_actions['CUSTOM'] = self.action_my_custom
```

### Change Cooldown Timer

```python
self.action_cooldown = 1.0  # 1 second between actions
```

### Use Multiple Cameras

```python
camera1 = QRCodeDetector(camera_index=0)  # Built-in
camera2 = QRCodeDetector(camera_index=1)  # USB
```

## Integration with Other Scripts

### Combine with Color Detection

You can combine QR code detection with color detection:

```python
from qr_code_detection import QRCodeDetector
# Use QR codes to select which color to track
# Use color detection to locate objects
# Use robot to pick up colored objects
```

## Resources

- **QR Code Guide**: See `QR_CODE_GUIDE.md` for detailed information
- **LeRobot Docs**: https://huggingface.co/docs/lerobot
- **pyzbar**: https://pypi.org/project/pyzbar/
- **OpenCV QR**: https://docs.opencv.org/4.x/de/dc3/classcv_1_1QRCodeDetector.html

## License

These scripts are part of the LeRobot project and follow the same Apache 2.0 license.

## Support

For issues or questions:
1. Check `QR_CODE_GUIDE.md` troubleshooting section
2. Review script comments
3. Test with simple examples first
4. Verify all dependencies installed



