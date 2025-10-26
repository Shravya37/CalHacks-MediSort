#!/usr/bin/env python3
"""
Generate Patient QR Codes
Creates test QR codes with medication information in JSON format.
"""

import json
import os

try:
    import qrcode
    from PIL import Image, ImageDraw, ImageFont
    QR_AVAILABLE = True
except ImportError:
    QR_AVAILABLE = False
    print("ERROR: qrcode library not installed")
    print("Install with: pip install qrcode[pil]")
    exit(1)


def generate_patient_qr(patient_data: dict, filename: str, label: str = None):
    """Generate a QR code with patient medication data in JSON format."""
    
    # Convert to JSON string
    json_data = json.dumps(patient_data)
    
    # Create QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(json_data)
    qr.make(fit=True)
    
    # Create image
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Add label if provided
    if label:
        # Convert to RGB if needed
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Create new image with space for label
        width, height = img.size
        new_height = height + 80
        new_img = Image.new('RGB', (width, new_height), 'white')
        new_img.paste(img, (0, 0))
        
        # Add text
        draw = ImageDraw.Draw(new_img)
        try:
            # Try to use a nice font
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 30)
        except:
            # Fallback to default font
            font = ImageFont.load_default()
        
        # Center the text
        bbox = draw.textbbox((0, 0), label, font=font)
        text_width = bbox[2] - bbox[0]
        text_x = (width - text_width) // 2
        text_y = height + 10
        
        draw.text((text_x, text_y), label, fill='black', font=font)
        
        # Add JSON preview (smaller)
        try:
            small_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 12)
        except:
            small_font = font
        
        json_preview = json_data if len(json_data) <= 40 else json_data[:37] + "..."
        bbox = draw.textbbox((0, 0), json_preview, font=small_font)
        text_width = bbox[2] - bbox[0]
        text_x = (width - text_width) // 2
        
        draw.text((text_x, height + 50), json_preview, fill='gray', font=small_font)
        
        img = new_img
    
    # Save
    img.save(filename)
    print(f"Created: {filename}")
    print(f"  Data: {json_data}")


def generate_sample_qr_codes(output_dir: str = "patient_qr_codes"):
    """Generate sample patient QR codes for testing."""
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    print("Generating Sample Patient QR Codes")
    print("=" * 70)
    
    # Sample data with 4 fields
    patients_4_fields = [
        {
            "medication": "Aspirin",
            "patient": "John Smith",
            "dosage": "100mg",
            "time": "08:00"
        },
        {
            "medication": "Metformin",
            "patient": "Jane Doe",
            "dosage": "500mg",
            "time": "12:00"
        },
        {
            "medication": "Lisinopril",
            "patient": "Bob Johnson",
            "dosage": "10mg",
            "time": "18:00"
        },
        {
            "medication": "Atorvastatin",
            "patient": "Alice Williams",
            "dosage": "20mg",
            "time": "20:00"
        }
    ]
    
    # Sample data with 2 fields
    patients_2_fields = [
        {
            "medication": "Ibuprofen",
            "patient": "Charlie Brown"
        },
        {
            "medication": "Amoxicillin",
            "patient": "Diana Prince"
        }
    ]
    
    print("\nGenerating 4-field QR codes...")
    for i, data in enumerate(patients_4_fields, 1):
        filename = os.path.join(output_dir, f"patient_{i}_4fields.png")
        label = f"Patient: {data['patient']}"
        generate_patient_qr(data, filename, label)
    
    print("\nGenerating 2-field QR codes...")
    for i, data in enumerate(patients_2_fields, 1):
        filename = os.path.join(output_dir, f"patient_{i}_2fields.png")
        label = f"Patient: {data['patient']}"
        generate_patient_qr(data, filename, label)
    
    print("\n" + "=" * 70)
    print(f"Generated {len(patients_4_fields) + len(patients_2_fields)} QR codes in '{output_dir}/'")
    print("\nUsage:")
    print("  1. Print the QR codes")
    print("  2. Run: python patient_qr_json_scanner.py")
    print("  3. Show QR codes to camera")
    print("  4. Only the patient name will be extracted and displayed")
    print("=" * 70)


def generate_custom_patient_qr(patient: str, medication: str = None, 
                               dosage: str = None, time: str = None,
                               output_file: str = None):
    """Generate a custom patient QR code."""
    
    # Build data dict
    data = {}
    
    if medication:
        data["medication"] = medication
    
    data["patient"] = patient  # Always include patient
    
    if dosage:
        data["dosage"] = dosage
    
    if time:
        data["time"] = time
    
    # Generate filename if not provided
    if output_file is None:
        safe_name = patient.replace(" ", "_").lower()
        output_file = f"patient_qr_{safe_name}.png"
    
    # Generate QR code
    label = f"Patient: {patient}"
    generate_patient_qr(data, output_file, label)
    
    print(f"\n✓ Custom QR code created: {output_file}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # Custom QR code mode
        patient = sys.argv[1]
        medication = sys.argv[2] if len(sys.argv) > 2 else None
        dosage = sys.argv[3] if len(sys.argv) > 3 else None
        time_val = sys.argv[4] if len(sys.argv) > 4 else None
        output = sys.argv[5] if len(sys.argv) > 5 else None
        
        print(f"Generating custom QR code for patient: {patient}")
        generate_custom_patient_qr(patient, medication, dosage, time_val, output)
    else:
        # Generate all sample QR codes
        generate_sample_qr_codes()
        
        print("\n" + "=" * 70)
        print("To generate custom QR codes:")
        print("  python generate_patient_qr.py PATIENT [MEDICATION] [DOSAGE] [TIME] [OUTPUT]")
        print("\nExamples:")
        print("  # 2 fields")
        print("  python generate_patient_qr.py 'John Doe' 'Aspirin'")
        print("\n  # 4 fields")
        print("  python generate_patient_qr.py 'Jane Smith' 'Metformin' '500mg' '08:00'")
        print("=" * 70)



