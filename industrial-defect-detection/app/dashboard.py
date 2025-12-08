#!/usr/bin/env python
# coding: utf-8

# In[3]:


from pathlib import Path

import numpy as np
import streamlit as st
from PIL import Image
from ultralytics import YOLO


# -----------------------------------
# 공통: 프로젝트 루트 찾기
# -----------------------------------
def get_project_root() -> Path:
    """
    src / app / notebooks 어디에서 실행해도
    industrial-defect-detection 폴더를 기준으로 잡기 위한 함수.
    """
    cwd = Path.cwd().resolve()
    if cwd.name in ("src", "app", "notebooks"):
        return cwd.parent
    return cwd


PROJECT_ROOT = get_project_root()


# -----------------------------------
# 공통: YOLO 모델 로드
# -----------------------------------
@st.cache_resource
def load_model() -> YOLO:
    """
    runs/neu_defect 아래에서
    가장 최근 yolov8n_v* run의 best.pt를 찾아서 로드한다.
    *_pred_* 폴더는 제외한다.
    """
    runs_dir = PROJECT_ROOT / "runs" / "neu_defect"
    if not runs_dir.exists():
        st.error(f"runs 폴더를 찾을 수 없습니다: {runs_dir}")
        st.stop()

    cand_dirs = [
        d
        for d in runs_dir.glob("yolov8n_v*")
        if d.is_dir() and "pred" not in d.name
    ]
    if not cand_dirs:
        st.error(f"yolov8n_v* 학습 결과 폴더를 찾을 수 없습니다: {runs_dir}")
        st.stop()

    cand_dirs = sorted(cand_dirs, key=lambda p: p.stat().st_mtime, reverse=True)
    last_run = cand_dirs[0]
    weights = last_run / "weights" / "best.pt"

    if not weights.exists():
        st.error(f"best.pt 가중치를 찾을 수 없습니다: {weights}")
        st.stop()

    st.sidebar.success(f"현재 모델: {last_run.name}")
    return YOLO(str(weights))


# -----------------------------------
# 메인 대시보드
# -----------------------------------
def main():
    st.set_page_config(
        page_title="NEU 표면 결함 검사 대시보드",
        layout="wide",
    )

    st.title("🛠 NEU 표면 결함 검사 대시보드")
    st.caption("YOLOv8 기반 · 제조 공정용 표면 불량 탐지 데모")

    # -----------------------------
    # 사이드바: 검사 설정
    # -----------------------------
    with st.sidebar:
        st.header("⚙ 검사 설정")

        conf_th = st.slider(
            "Confidence Threshold",
            min_value=0.1,
            max_value=0.9,
            value=0.3,   # F1 기준으로 적당했던 값
            step=0.05,
            help="모델이 '불량이다'라고 판단하는 최소 확신 수준입니다.",
        )

        iou_th = st.slider(
            "IoU Threshold (NMS)",
            min_value=0.3,
            max_value=0.9,
            value=0.5,
            step=0.05,
            help="겹쳐 있는 박스들을 하나로 합칠 때 기준이 되는 값입니다.",
        )

        st.markdown("---")
        st.markdown("### Threshold(기준값) 안내")
        st.markdown(
            """
**● Confidence Threshold (왼쪽 슬라이더)**  
- 슬라이더를 **오른쪽으로** 올리면  
  → 모델이 **아주 확실한 경우에만** 불량으로 표시합니다.  
  → **거짓 알람(정상인데 불량으로 뜨는 경우)** 은 줄고,  
     **불량을 놓치는 경우**는 늘어날 수 있습니다.  

- 슬라이더를 **왼쪽으로** 내리면  
  → **조금만 이상해도** 불량으로 표시합니다.  
  → **불량을 놓칠 가능성은 줄지만**,  
     **정상 제품도 불량으로 표시될 수 있습니다.**

**● IoU Threshold (NMS, 오른쪽 슬라이더)**  
- 같은 위치에 박스가 여러 개 겹쳐 있을 때  
  **얼마나 겹치면 하나로 본다고 할지** 정하는 값입니다.  
- 일반적으로 0.5~0.6 정도를 권장하며,  
  특별한 이유가 없으면 **기본값 그대로 사용**하셔도 됩니다.
            """
        )

    model = load_model()

    # 레이아웃: 좌/우 컬럼
    col_left, col_right = st.columns(2)

    with col_left:
        uploaded = st.file_uploader(
            "검사할 이미지를 업로드하세요 (jpg/png)",
            type=["jpg", "jpeg", "png"],
            accept_multiple_files=False,
        )

        if uploaded is not None:
            # 1) 원본 이미지 표시
            img = Image.open(uploaded).convert("RGB")
            st.image(img, caption="원본 이미지", use_container_width=True)

            # 2) YOLO 추론 (BytesIO 대신 numpy array로 전달)
            with st.spinner("🔍 결함 검사 중..."):
                results = model.predict(
                    source=np.array(img),  # <-- 여기서 바로 이미지 배열 전달
                    imgsz=640,
                    conf=conf_th,
                    iou=iou_th,
                    save=False,
                    verbose=False,
                )

            pred = results[0]

            # 3) 결과 이미지(BGR)를 RGB로 변환해서 표시
            result_bgr = pred.plot()
            result_rgb = Image.fromarray(result_bgr[:, :, ::-1])
            st.image(result_rgb, caption="검사 결과", use_container_width=True)

            # ---------------------------------
            # 우측: 요약 정보 및 알람
            # ---------------------------------
            with col_right:
                st.subheader("검사 요약")

                num_boxes = len(pred.boxes)
                if num_boxes > 0:
                    st.error(f"⚠ 불량 의심 영역 {num_boxes}개 발견")

                    cls_ids = pred.boxes.cls.cpu().numpy().astype(int)
                    scores = pred.boxes.conf.cpu().numpy()
                    names = model.names

                    unique_ids, counts = np.unique(cls_ids, return_counts=True)

                    summary_rows = []
                    for cid, cnt in zip(unique_ids, counts):
                        cname = names[int(cid)]
                        cls_scores = scores[cls_ids == cid]
                        summary_rows.append(
                            {
                                "class_id": int(cid),
                                "class_name": cname,
                                "count": int(cnt),
                                "avg_confidence": float(cls_scores.mean()),
                            }
                        )

                    st.table(summary_rows)

                    st.markdown("**❗ 알람 안내**")
                    st.markdown(
                        "- 불량 의심 품목이 발견되었습니다.\n"
                        "- 해당 롤/코일을 추가 육안 검사 또는 재검사 공정으로 전달해 주세요."
                    )

                    # (선택) 경고음 재생: app/alert.wav 가 있을 때만
                    alert_wav = PROJECT_ROOT / "app" / "alert.wav"
                    if alert_wav.exists():
                        st.audio(str(alert_wav), autoplay=True)

                else:
                    st.success("✅ 불량 의심 영역이 탐지되지 않았습니다.")

                st.markdown("---")
                st.caption(
                    "※ 본 데모는 NEU Surface Defect 데이터셋으로 학습된 프로토타입입니다. "
                    "실제 라인 적용 시에는 설비/조명/해상도에 맞춘 재학습이 필요합니다."
                )
        else:
            with col_right:
                st.info("좌측에서 이미지를 업로드하면 검사 결과가 이 영역에 표시됩니다.")


if __name__ == "__main__":
    main()


# In[ ]:




