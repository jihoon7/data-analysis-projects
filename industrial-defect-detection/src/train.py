#!/usr/bin/env python
# coding: utf-8

# In[5]:


from pathlib import Path
from ultralytics import YOLO


def get_project_root() -> Path:
    try:
        here = Path(__file__).resolve()
        return here.parents[1]  # industrial-defect-detection/
    except NameError:
        cwd = Path.cwd().resolve()
        return cwd.parent if cwd.name == "src" else cwd


PROJECT_ROOT = get_project_root()


def main(epochs: int = 40, imgsz: int = 640, batch: int = 16):
    data_cfg = PROJECT_ROOT / "data" / "neu.yaml"  # ← 이 이름이랑 파일 이름이랑 꼭 일치!

    model = YOLO("yolov8n.pt")

    model.train(
        data=str(data_cfg),
        epochs=epochs,
        imgsz=imgsz,
        batch=batch,
        project=str(PROJECT_ROOT / "runs" / "neu_defect"),
        name="yolov8n_v1",
        workers=4,
    )

    print("학습 완료: runs/neu_defect/yolov8n_v1 폴더를 확인하세요.")


if __name__ == "__main__":
    main()


# In[ ]:




