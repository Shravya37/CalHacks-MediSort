#!/usr/bin/env python

"""
GENERATE QR CODES FOR MEDICATION DELIVERY

This script generates QR codes for all 3 patient positions.
Each QR code contains JSON data with patient info and position number.

Install required package first:
    pip install qrcode[pil]
"""

import json
from pathlib import Path

try:
    import qrcode
except ImportError:
    print("❌ qrcode package not installed!")
    print("\nInstall it with:")
    print("    pip install qrcode[pil]")
    exit(1)


# ========================================
# Patient Data
# ========================================

patients = [
    {
        "position": 1,
        "patient_name": "John Smith",
        "patient_id": "P001",
        "room": "Room 101",
        "medication": "Aspirin 100mg",
        "dosage": "1 tablet, twice daily",
    },
    {
        "position": 2,
        "patient_name": "Jane Doe",
        "patient_id": "P002",
        "room": "Room 102",
        "medication": "Metformin 500mg",
        "dosage": "1 tablet, with meals",
    },
    {
        "position": 3,
        "patient_name": "Bob Johnson",
        "patient_id": "P003",
        "room": "Room 103",
        "medication": "Lisinopril 10mg",
        "dosage": "1 tablet, morning",
    },
]

# ========================================
# Generate QR Codes
# ========================================

def generate_qr_code(data: dict, filename: str):
    """
    Generate QR code image from data.
    
    Args:
        data: Dictionary to encode in QR code
        filename: Output filename (e.g., "patient1.png")
    """
    # Create QR code
    qr = qrcode.QRCode(
        version=1,  # Controls size (1 is smallest)
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,  # Size of each box in pixels
        border=4,  # Border size in boxes
    )
    
    # Add data as JSON string
    qr.add_data(json.dumps(data))
    qr.make(fit=True)
    
    # Create image
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Save
    img.save(filename)
    print(f"✅ Created {filename}")


def main():
    print("\n" + "=" * 60)
    print("  QR CODE GENERATOR")
    print("=" * 60)
    print(f"\nGenerating QR codes for {len(patients)} patients...")
    print("=" * 60 + "\n")
    
    # Create output directory
    output_dir = Path(__file__).parent / "qr_codes"
    output_dir.mkdir(exist_ok=True)
    
    # Generate each QR code
    for patient in patients:
        position = patient["position"]
        filename = output_dir / f"patient{position}_qr.png"
        
        print(f"\nPatient {position}:")
        print(f"  Name: {patient['patient_name']}")
        print(f"  Room: {patient['room']}")
        print(f"  Medication: {patient['medication']}")
        
        generate_qr_code(patient, str(filename))
    
    print("\n" + "=" * 60)
    print(f"✅ Generated {len(patients)} QR codes!")
    print("=" * 60)
    print(f"\nQR codes saved to: {output_dir}")
    print("\nNext steps:")
    print("1. Print the QR codes")
    print("2. Test scanning with: python tests/test_qr_scanner.py")
    print("3. Record robot episodes")
    print("4. Run full system: python tests/qr_replay_delivery.py")
    print("=" * 60 + "\n")
    
    # Also create a summary file
    summary_file = output_dir / "patients_summary.txt"
    with open(summary_file, 'w') as f:
        f.write("PATIENT SUMMARY\n")
        f.write("=" * 60 + "\n\n")
        for patient in patients:
            f.write(f"Position {patient['position']}: {patient['patient_name']}\n")
            f.write(f"  Room: {patient['room']}\n")
            f.write(f"  Medication: {patient['medication']}\n")
            f.write(f"  Dosage: {patient['dosage']}\n")
            f.write(f"  QR Code: patient{patient['position']}_qr.png\n\n")
    
    print(f"📋 Summary saved to: {summary_file}\n")


if __name__ == "__main__":
    main()

