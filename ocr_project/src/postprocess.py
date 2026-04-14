import re
from typing import Any, Dict, List


def parse_ocr_results(results: List[Any]) -> List[str]:
    texts = []
    for item in results:
        if len(item) >= 2:
            texts.append(str(item[1]).strip())
    return texts


def normalize_text(texts: List[str]) -> str:
    return " ".join(texts).strip()


def fix_common_ocr_errors(text: str) -> str:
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
    }

    fixed = []
    for ch in text:
        fixed.append(replace_map.get(ch, ch))
    return "".join(fixed)


def extract_card_info(texts: List[str]) -> Dict[str, Any]:
    joined = normalize_text(texts)
    joined = fix_common_ocr_errors(joined)

    card_number = None
    expiry_date = None

    # 카드번호 후보 추출
    card_candidate = re.sub(r"[^0-9]", "", joined)
    if len(card_candidate) >= 16:
        card_number = card_candidate[:16]

    # MMYY 형태도 허용
    expiry_match = re.search(r"(\d{2})[ /-]?(\d{2})", joined)
    if expiry_match:
        mm = expiry_match.group(1)
        yy = expiry_match.group(2)

        if 1 <= int(mm) <= 12:
            expiry_date = f"{mm}/{yy}"

    return {
        "card_number": card_number,
        "expiry_date": expiry_date,
        "raw_text": texts,
        "normalized_text": joined,
    }


def extract_id_info(texts: List[str]) -> Dict[str, Any]:
    joined = normalize_text(texts)

    name = None
    id_number = None
    birth_date = None

    id_pattern = r"(\d{6}-?\d{7})"
    birth_pattern = r"(\d{4}[.\-/]\d{2}[.\-/]\d{2})"

    id_match = re.search(id_pattern, joined)
    birth_match = re.search(birth_pattern, joined)

    if id_match:
        id_number = id_match.group(1)

    if birth_match:
        birth_date = birth_match.group(1)

    for text in texts:
        if re.search(r"[가-힣]{2,4}", text):
            if "주민등록" not in text and "대한민국" not in text:
                name = text
                break

    return {
        "name": name,
        "id_number": id_number,
        "birth_date": birth_date,
        "raw_text": texts,
    }


def build_autofill_fields(document_type: str, parsed: Dict[str, Any]) -> Dict[str, Any]:
    if document_type == "card":
        return {
            "card_number_input": parsed.get("card_number"),
            "expiry_input": parsed.get("expiry_date"),
        }

    if document_type == "id":
        return {
            "name_input": parsed.get("name"),
            "id_number_input": parsed.get("id_number"),
            "birth_date_input": parsed.get("birth_date"),
        }

    return {}