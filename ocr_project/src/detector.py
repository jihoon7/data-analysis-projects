import os


def infer_document_type(file_name: str) -> str:
    name = os.path.basename(file_name).lower()

    if "card" in name:
        return "card"
    if "id" in name:
        return "id"

    return "unknown"