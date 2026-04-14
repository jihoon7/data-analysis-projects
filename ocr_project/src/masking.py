import cv2
import re
from typing import Any, Dict, List


def normalize_for_match(text: str) -> str:
    replace_map = {
        "O": "0",
        "D": "0",
        "Q": "0",
        "I": "1",
        "L": "1",
        "Z": "2",
        "S": "5",
        "B": "8",
        "G": "6",
        "g": "9",
        " ": "",
        "-": "",
        "/": "",
        ".": "",
    }

    result = []
    for ch in text:
        result.append(replace_map.get(ch, ch))
    return "".join(result)


def mask_card_number(card_number: str | None) -> str | None:
    if not card_number:
        return None

    digits = re.sub(r"[^0-9]", "", card_number)
    if len(digits) != 16:
        return card_number

    return f"{digits[:4]}-********-{digits[-4:]}"


def mask_id_number(id_number: str | None) -> str | None:
    if not id_number:
        return None

    digits = re.sub(r"[^0-9]", "", id_number)
    if len(digits) != 13:
        return id_number

    return f"{digits[:6]}-*******"


def apply_text_masking(document_type: str, parsed: Dict[str, Any]) -> Dict[str, Any]:
    result = dict(parsed)

    if document_type == "card":
        result["card_number"] = mask_card_number(parsed.get("card_number"))

    if document_type == "id":
        result["id_number"] = mask_id_number(parsed.get("id_number"))

    return result


def _draw_mask_box(image, bbox, padding: int = 4, middle_only: bool = False):
    xs = [int(p[0]) for p in bbox]
    ys = [int(p[1]) for p in bbox]

    x1 = max(0, min(xs) - padding)
    y1 = max(0, min(ys) - padding)
    x2 = min(image.shape[1], max(xs) + padding)
    y2 = min(image.shape[0], max(ys) + padding)

    if middle_only:
        width = x2 - x1
        mid_x1 = x1 + int(width * 0.25)
        mid_x2 = x1 + int(width * 0.75)
        cv2.rectangle(image, (mid_x1, y1), (mid_x2, y2), (0, 0, 0), -1)
    else:
        cv2.rectangle(image, (x1, y1), (x2, y2), (0, 0, 0), -1)


def create_masked_image(image, document_type: str, ocr_results: List[Any], parsed: Dict[str, Any]):
    masked = image.copy()

    for item in ocr_results:
        if len(item) < 2:
            continue

        bbox, text = item[0], str(item[1]).strip()
        normalized = normalize_for_match(text)
        digits_only = re.sub(r"[^0-9]", "", normalized)

        if document_type == "card":
            # 카드번호 후보: 12자리 이상이면 카드번호 줄로 간주
            if len(digits_only) >= 12:
                _draw_mask_box(masked, bbox, middle_only=True)

        elif document_type == "id":
            # 주민번호 후보: 13자리면 전체 마스킹
            if len(digits_only) == 13:
                _draw_mask_box(masked, bbox, middle_only=False)

    return masked