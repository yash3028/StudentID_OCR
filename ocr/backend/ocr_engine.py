import cv2
import easyocr
import numpy as np

reader = easyocr.Reader(["en", "de"], gpu=False)

def preprocess_image(image):
    height, width = image.shape[:2]

    if width < 1500:
        scale = 2
        image = cv2.resize(
            image,
            None,
            fx=scale,
            fy=scale,
            interpolation=cv2.INTER_CUBIC
        )
    return image
def perform_ocr(image):
    processed_image = preprocess_image(image)

    results = reader.readtext(
        processed_image,
        detail=1,
        paragraph=False
    )

    extracted_text = []
    for result in results:
        bbox, text, confidence = result
        extracted_text.append({
            "text": text.strip(),
            "confidence": float(confidence),
            "bbox": bbox,
            "image_width": processed_image.shape[1],
            "image_height": processed_image.shape[0]
        })
    return extracted_text