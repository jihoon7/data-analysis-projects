import json
from src.pipeline import run_pipeline

if __name__ == "__main__":
    sample_path = "data/sample/card_01.jpg"

    result = run_pipeline(sample_path, use_masking=True, save_output=True)

    print(json.dumps(result, ensure_ascii=False, indent=2))