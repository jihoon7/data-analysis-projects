import os
import cv2
from typing import Dict, Any

from src.detector import infer_document_type
from src.preprocess import preprocess_for_ocr
from src.ocr_engine import OCREngine
from src.postprocess import (
    parse_ocr_results,
    extract_card_info,
    extract_id_info,
)
from src.masking import apply_text_masking, create_masked_image

ocr_engine = OCREngine()


def run_pipeline(image_path: str, save_output: bool = True) -> Dict[str, Any]:
    image = cv2.imread(image_path)

    if image is None:
        raise ValueError(f"이미지를 불러오지 못했습니다: {image_path}")

    document_type = infer_document_type(image_path)
    processed_image = preprocess_for_ocr(image)

    ocr_results = ocr_engine.read_text(processed_image)
    texts = parse_ocr_results(ocr_results)

    if document_type == "card":
        parsed = extract_card_info(texts)
    elif document_type == "id":
        parsed = extract_id_info(texts)
    else:
        parsed = {"raw_text": texts}

    masked_text_result = apply_text_masking(document_type, parsed)

    output_image_path = None
    masked_image_path = None

    if save_output:
        os.makedirs("data/output", exist_ok=True)

        output_image_path = os.path.join("data/output", os.path.basename(image_path))
        cv2.imwrite(output_image_path, image)

        masked_image = create_masked_image(image, document_type, ocr_results, parsed)
        masked_image_path = os.path.join(
            "data/output",
            f"masked_{os.path.basename(image_path)}"
        )
        cv2.imwrite(masked_image_path, masked_image)

    return {
        "image_path": image_path,
        "document_type": document_type,
        "output_image_path": output_image_path,
        "masked_image_path": masked_image_path,
        "ocr_texts": texts,
        "parsed": parsed,
        "masked_text_result": masked_text_result,
    }