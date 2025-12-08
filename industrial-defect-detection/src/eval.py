#!/usr/bin/env python
# coding: utf-8

# In[2]:


from pathlib import Path
from ultralytics import YOLO


def get_project_root() -> Path:
    try:
        here = Path(__file__).resolve()
        return here.parents[1]
    except NameError:
        cwd = Path.cwd().resolve()
        return cwd.parent if cwd.name == "src" else cwd


PROJECT_ROOT = get_project_root()


def main():
    weights = PROJECT_ROOT / "runs" / "neu_defect" / "yolov8n_v15" / "weights" / "best.pt"
    data_cfg = PROJECT_ROOT / "data" / "neu.yaml"

    if not weights.exists():
        raise FileNotFoundError(f"가중치를 찾을 수 없습니다: {weights}")

    model = YOLO(str(weights))
    metrics = model.val(data=str(data_cfg))

    print("\n[평가 결과]")
    for k, v in metrics.results_dict.items():
        print(f"{k}: {v}")

    print(
        """
- mAP50    : IoU 0.5 기준 mAP
- mAP50-95 : IoU 0.5~0.95까지 평균
"""
    )


if __name__ == "__main__":
    main()


# In[ ]:




