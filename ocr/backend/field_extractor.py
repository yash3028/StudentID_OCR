
import re
def clean_text(text):
    return re.sub(r"\s+", " ", text).strip()

def extract_name(ocr_results):
    candidates = []

    for item in ocr_results:
        text = item["text"].strip()
        confidence = item["confidence"]
        bbox = item.get("bbox")

        if not text or not bbox:
            continue

        if not re.fullmatch(r"[A-Za-z\s\-]+", text):
            continue

        words = text.split()

        if not 2 <= len(words) <= 5:
            continue

        y_coordinates = [point[1] for point in bbox]
        y_center = sum(y_coordinates) / len(y_coordinates)

        image_height = item.get("image_height", 0)

        if image_height == 0:
            continue

        y_position = y_center / image_height

        if not 0.32 <= y_position <= 0.55:
            continue

        word_score = min(len(words) / 4, 1.0)

        score = (
            confidence * 0.75
            + word_score * 0.25
        )

        candidates.append({
            "text": text,
            "confidence": confidence,
            "score": score
        })

    if not candidates:
        return {
            "value": None,
            "confidence": 0.0
        }

    best = max(candidates, key=lambda x: x["score"])

    return {
        "value": best["text"],
        "confidence": best["confidence"]
    }


def extract_course(ocr_results):
    for item in ocr_results:
        text = item["text"]

        match = re.search(
            r"(Data\s*Science\s*\(?M\.?\s*Sc\.?\)?|"
            r"Computer\s*Science\s*\(?M\.?\s*Sc\.?\)?|"
            r".*M\.?\s*Sc\.?)",
            text,
            re.IGNORECASE
        )

        if match:
            return {
                "value": clean_text(match.group(0)),
                "confidence": item["confidence"]
            }

    return {"value": None, "confidence": 0.0}

def extract_matriculation_number(ocr_results):
    for item in ocr_results:
        text = item["text"]

        if re.search(
            r"matrikel|matriculation|student.?id",
            text,
            re.IGNORECASE
        ):
            digits = re.findall(r"\d{6,10}", text)

            if digits:
                return {
                    "value": digits[0],
                    "confidence": item["confidence"]
                }

def extract_birth_date(ocr_results):
    date_pattern = r"\b\d{2}[./-]\d{2}[./-]\d{4}\b"

    for item in ocr_results:
        text = item["text"]

        if re.search(r"geb|birth|datum", text, re.IGNORECASE):
            match = re.search(date_pattern, text)

            if match:
                return {
                    "value": match.group(0),
                    "confidence": item["confidence"]
                }
def extract_student_id_fields(ocr_results):
    return {
        "document_type": "student_id",
        "fields": {
            "name": extract_name(ocr_results),
            "course": extract_course(ocr_results),
            "matriculation_number": extract_matriculation_number(ocr_results),
            "geburtsdatum": extract_birth_date(ocr_results)
        },
        "raw_text": [
            {
                "text": item["text"],
                "confidence": item["confidence"]
            }
            for item in ocr_results
        ]
    }
