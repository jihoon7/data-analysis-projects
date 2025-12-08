#!/usr/bin/env python
# coding: utf-8

# In[8]:


from pathlib import Path
from ultralytics import YOLO

# 프로젝트 루트 찾기 (src/notebooks 어디에서 돌려도 안전하게)
def get_project_root() -> Path:
    cwd = Path.cwd().resolve()
    if cwd.name in ("src", "notebooks"):
        return cwd.parent
    return cwd

PROJECT_ROOT = get_project_root()
print("[PROJECT_ROOT]", PROJECT_ROOT)

def run_inference(split: str = "valid", conf: float = 0.25):
    # 1) 가장 최근 yolov8n_v* run 폴더 찾기
    runs_dir = PROJECT_ROOT / "runs" / "neu_defect"
    print("[runs_dir]", runs_dir)

    cand_dirs = sorted(
        runs_dir.glob("yolov8n_v*"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )

    if not cand_dirs:
        raise FileNotFoundError(f"runs/neu_defect 안에 yolov8n_v* 폴더가 없습니다: {runs_dir}")

    last_run = cand_dirs[0]
    weights = last_run / "weights" / "best.pt"

    if not weights.exists():
        raise FileNotFoundError(f"가중치를 찾을 수 없습니다: {weights}")

    print("[inference] 사용할 run:", last_run.name)
    print("[inference] 사용할 weights:", weights)

    # 2) 이미지 폴더
    img_dir = PROJECT_ROOT / "data" / "raw" / "NEU-DET" / split / "images"
    if not img_dir.exists():
        raise FileNotFoundError(f"이미지 폴더를 찾을 수 없습니다: {img_dir}")

    # 3) 예측 실행
    model = YOLO(str(weights))

    save_name = f"{last_run.name}_pred_{split}"

    model.predict(
        source=str(img_dir),
        imgsz=640,
        conf=conf,
        project=str(PROJECT_ROOT / "runs" / "neu_defect"),
        name=save_name,
        save=True,
    )

    print(f"완료! runs/neu_defect/{save_name} 에서 결과 이미지를 확인하세요.")

run_inference("valid", conf=0.25)


# In[ ]:





# In[ ]:




