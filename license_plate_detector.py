"""
Automatic License Plate Detection and Recognition System
Uses YOLOv11 license-plate model for detection and EasyOCR for character recognition
"""

import os
from pathlib import Path
import cv2
import numpy as np
from ultralytics import YOLO
import easyocr
import re

# License plate model - trained on 10k+ images (HuggingFace)
LICENSE_PLATE_MODEL_URL = "https://huggingface.co/morsetechlab/yolov11-license-plate-detection/resolve/main/license-plate-finetune-v1n.pt"
LICENSE_PLATE_MODEL_PATH = "license-plate-finetune-v1n.pt"

class LicensePlateDetector:
    def __init__(self, model_path=None):
        """
        Initialize the detector with YOLO model and OCR reader

        Args:
            model_path: Path to YOLO model weights. If None, uses license-plate-specific model.
        """
        if model_path is None:
            model_path = self._get_license_plate_model()
        print("Loading YOLO model...")
        self.model = YOLO(model_path)
        print("Loading OCR reader...")
        self.reader = easyocr.Reader(['en'], gpu=False)
        print("✓ Models loaded successfully\n")

    def _get_license_plate_model(self):
        """Download license-plate-specific model if not present."""
        if not os.path.exists(LICENSE_PLATE_MODEL_PATH):
            print(f"Downloading license plate model (~5.5MB)...")
            try:
                import urllib.request
                urllib.request.urlretrieve(LICENSE_PLATE_MODEL_URL, LICENSE_PLATE_MODEL_PATH)
            except Exception as e:
                print(f"Download failed: {e}")
                print("Falling back to generic yolo11n.pt (less accurate for plates)")
                return "yolo11n.pt"
        return LICENSE_PLATE_MODEL_PATH

    def detect_plates(self, image_path):
        """
        Detect license plates in an image using YOLO

        Args:
            image_path: Path to input image

        Returns:
            List of cropped plate images with their bounding boxes
        """
        # Read the image
        image = cv2.imread(image_path)

        # Run YOLO detection
        # conf=0.25 means only keep detections with >25% confidence
        results = self.model(image, conf=0.25, verbose=False)

        detected_plates = []

        # Process each detection
        for result in results:
            boxes = result.boxes  # Get bounding boxes

            for box in boxes:
                # Extract coordinates (x1, y1, x2, y2)
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                confidence = float(box.conf[0])

                # Crop the plate region from original image
                plate_crop = image[y1:y2, x1:x2]

                detected_plates.append({
                    'crop': plate_crop,
                    'bbox': (x1, y1, x2, y2),
                    'confidence': confidence
                })

        return image, detected_plates

    def _preprocess_plate(self, plate_image):
        """Preprocess plate crop for better OCR: resize, grayscale, contrast."""
        if plate_image is None or plate_image.size == 0:
            return plate_image
        h, w = plate_image.shape[:2]
        if h < 20 or w < 20:
            return plate_image
        # Resize to minimum height for OCR (helps with small crops)
        min_height = 64
        if h < min_height:
            scale = min_height / h
            plate_image = cv2.resize(plate_image, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        # Convert to grayscale
        gray = cv2.cvtColor(plate_image, cv2.COLOR_BGR2GRAY) if len(plate_image.shape) == 3 else plate_image
        # Contrast enhancement
        gray = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX)
        # Optional: mild sharpen
        kernel = np.array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]])
        gray = cv2.filter2D(gray, -1, kernel)
        return gray

    def recognize_text(self, plate_image):
        """
        Extract text from cropped plate image using OCR

        Args:
            plate_image: Cropped image of license plate

        Returns:
            Recognized text string
        """
        # Preprocess for better OCR
        processed = self._preprocess_plate(plate_image)
        if processed is None:
            return ""
        # Allowlist: only letters and digits (standard license plate chars)
        allowlist = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        results = self.reader.readtext(
            processed,
            allowlist=allowlist,
            contrast_ths=0.1,
            adjust_contrast=0.5,
        )
        # Concatenate all detected text
        text = ""
        for (bbox, detected_text, confidence) in results:
            text += detected_text + " "
        # Clean up the text
        text = text.strip().upper()
        text = re.sub(r'[^A-Z0-9]', '', text)
        return text

    def process_image(self, image_path, output_dir="output"):
        """
        Complete pipeline: detect plates and recognize text

        Args:
            image_path: Path to input image
            output_dir: Directory to save annotated images
        """
        print(f"Processing: {image_path}")

        # Step 1: Detect license plates
        image, plates = self.detect_plates(image_path)

        if len(plates) == 0:
            print(f"  ⚠ No license plates detected\n")
            return []

        results = []

        # Step 2: Recognize text from each detected plate
        for idx, plate_data in enumerate(plates):
            plate_crop = plate_data['crop']
            bbox = plate_data['bbox']
            conf = plate_data['confidence']

            # OCR recognition
            plate_text = self.recognize_text(plate_crop)

            results.append({
                'text': plate_text,
                'confidence': conf,
                'bbox': bbox
            })

            print(f"  Plate {idx+1}: {plate_text} (confidence: {conf:.2f})")

            # Draw bounding box and text on original image
            x1, y1, x2, y2 = bbox
            cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(image, plate_text, (x1, y1-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # Save annotated image
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"result_{Path(image_path).name}")
        cv2.imwrite(output_path, image)
        print(f"  ✓ Saved result to: {output_path}\n")

        return results

    def process_folder(self, folder_path="images", output_dir="output"):
        """
        Process all images in a folder

        Args:
            folder_path: Path to folder containing images
            output_dir: Directory to save results
        """
        # Supported image formats
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.webp']

        # Get all image files
        image_files = []
        for ext in image_extensions:
            image_files.extend(Path(folder_path).glob(f"*{ext}"))
            image_files.extend(Path(folder_path).glob(f"*{ext.upper()}"))

        if len(image_files) == 0:
            print(f"No images found in '{folder_path}' folder")
            return

        print(f"Found {len(image_files)} images\n")
        print("="*60)

        all_results = {}

        # Process each image
        for img_path in image_files:
            results = self.process_image(str(img_path), output_dir)
            all_results[img_path.name] = results

        # Summary
        print("="*60)
        print(f"\nProcessing complete!")
        print(f"Total plates detected: {sum(len(r) for r in all_results.values())}")
        print(f"Results saved to: {output_dir}/")

        return all_results


def main():
    """
    Main function to run the license plate detection system
    """
    # Initialize detector (uses license-plate-specific model by default)
    detector = LicensePlateDetector()

    # Process all images in the 'images' folder
    # Creates 'output' folder with annotated results
    results = detector.process_folder(folder_path="images", output_dir="output")
    if results is None:
        return

    # Optional: Print all detected plates
    print("\n" + "="*60)
    print("SUMMARY OF ALL DETECTED PLATES:")
    print("="*60)
    for image_name, plates in results.items():
        if plates:
            print(f"\n{image_name}:")
            for i, plate in enumerate(plates, 1):
                print(f"  {i}. {plate['text']} (conf: {plate['confidence']:.2f})")


if __name__ == "__main__":
    main()
