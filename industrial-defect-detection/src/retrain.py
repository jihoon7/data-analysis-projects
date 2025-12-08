#!/usr/bin/env python
# coding: utf-8

# In[ ]:


from pathlib import Path
from ultralytics import YOLO

runs_dir = Path("runs/neu_defect")
cand_dirs = sorted(
    runs_dir.glob("yolov8n_v*"),
    key=lambda p: p.stat().st_mtime,
    reverse=True,
)

if not cand_dirs:
    raise FileNotFoundError(f"runs/neu_defect 안에 yolov8n_v* 폴더가 없습니다: {runs_dir}")

last_run = cand_dirs[0]
prev_weights = last_run / "weights" / "best.pt"

if not prev_weights.exists():
    raise FileNotFoundError(f"이전 가중치를 찾을 수 없습니다: {prev_weights}")

print("[retrain] 시작 가중치:", prev_weights)

data_cfg = "data/neu.yaml"

model = YOLO(str(prev_weights))

model.train(
    data=data_cfg,
    epochs=20,                # 추가로 더 돌릴 epoch 수
    imgsz=640,
    batch=16,
    project="runs/neu_defect",
    name=f"{last_run.name}_ft1",   # ex) yolov8n_v15_ft1
    workers=4,
)

print("재학습 완료!")

