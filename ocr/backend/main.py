from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware

import cv2
import numpy as np

from ocr_engine import perform_ocr
from field_extractor import extract_student_id_fields

app = FastAPI(
    title="Student ID OCR API",
    description="API for extracting student ID details from images",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "Student ID OCR API is running",
        "docs": "/docs"
    }
@app.post("/extract")
async def extract_student_id(file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a valid image file."
        )

    image_bytes = await file.read()

    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty file.")
    np_array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(np_array, cv2.IMREAD_COLOR)

    if image is None:
        raise HTTPException(
            status_code=400,
            detail="Unable to read uploaded image."
        )
    ocr_results = perform_ocr(image)
    extracted_data = extract_student_id_fields(ocr_results)
    return extracted_data

    