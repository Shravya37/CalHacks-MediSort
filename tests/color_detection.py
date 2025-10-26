import cv2
import numpy as np

# Initialize camera
cap = cv2.VideoCapture(0)

# Set camera properties
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 30)

# Define color ranges in HSV
colors = {
    'RED': {
        'lower1': np.array([0, 120, 70]),
        'upper1': np.array([10, 255, 255]),
        'lower2': np.array([170, 120, 70]),
        'upper2': np.array([180, 255, 255]),
        'bgr': (0, 0, 255)
    },
    'BLUE': {
        'lower': np.array([100, 150, 0]),
        'upper': np.array([124, 255, 255]),
        'bgr': (255, 0, 0)
    },
    'GREEN': {
        'lower': np.array([40, 40, 40]),
        'upper': np.array([80, 255, 255]),
        'bgr': (0, 255, 0)
    },
    'YELLOW': {
        'lower': np.array([20, 100, 100]),
        'upper': np.array([30, 255, 255]),
        'bgr': (0, 255, 255)
    },
    'ORANGE': {
        'lower': np.array([10, 100, 100]),
        'upper': np.array([20, 255, 255]),
        'bgr': (0, 165, 255)
    },
    'PURPLE': {
        'lower': np.array([130, 50, 50]),
        'upper': np.array([160, 255, 255]),
        'bgr': (128, 0, 128)
    }
}

print("Starting ALL COLOR detection!")
print("Press 'q' to quit")
print("Detecting: RED, BLUE, GREEN, YELLOW, ORANGE, PURPLE")
print("=" * 50)

frame_count = 0

while True:
    # Read frame from camera
    ret, frame = cap.read()
    
    if not ret:
        print("Failed to read frame from camera")
        break
    
    frame_count += 1
    
    # Convert BGR to HSV
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # Create a copy of the frame for drawing
    display_frame = frame.copy()
    
    # Track detected colors
    detected_colors = []
    
    # Check each color
    for color_name, color_data in colors.items():
        if color_name == 'RED':
            # Red has two ranges due to HSV wrap-around
            mask1 = cv2.inRange(hsv, color_data['lower1'], color_data['upper1'])
            mask2 = cv2.inRange(hsv, color_data['lower2'], color_data['upper2'])
            mask = mask1 + mask2
        else:
            mask = cv2.inRange(hsv, color_data['lower'], color_data['upper'])
        
        # Apply morphological operations to reduce noise
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Process each contour
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 500:  # Filter out small noise
                x, y, w, h = cv2.boundingRect(contour)
                
                # Draw bounding box
                cv2.rectangle(display_frame, (x, y), (x + w, y + h), color_data['bgr'], 2)
                
                # Draw label
                cv2.putText(display_frame, color_name, 
                           (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color_data['bgr'], 2)
                
                # Add to detected colors list
                detected_colors.append({
                    'color': color_name,
                    'area': int(area),
                    'position': (x, y)
                })
    
    # Print detected colors every 30 frames (about once per second)
    if frame_count % 30 == 0 and detected_colors:
        print(f"Frame {frame_count}: Detected colors:")
        for detection in detected_colors:
            print(f"  - {detection['color']} (area: {detection['area']}, pos: {detection['position']})")
        print("-" * 30)
    
    # Add status text to frame
    cv2.putText(display_frame, f"Colors detected: {len(detected_colors)}", 
               (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    # Display the frame
    cv2.imshow('All Color Detection', display_frame)
    
    # Handle key press
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        print("Quitting...")
        break

# Clean up
cap.release()
cv2.destroyAllWindows()
print("Color detection finished!")