# Industrial Surface Defect Detection (NEU-DET · YOLOv8)

제조 공정에서 발생하는 **표면 결함(surface defect)** 을 자동으로 검출하기 위해 진행한 프로젝트입니다.  
NEU Surface Defect Dataset을 사용해 YOLOv8을 학습했고,  
Streamlit으로 현장에서 바로 테스트할 수 있는 대시보드까지 구현했습니다.

---

## 1. 프로젝트 개요

**목표**

- 금속 표면 결함 이미지를 자동으로 탐지하는 Object Detection 모델 구축
- 결함 종류별 성능(F1, Precision, Recall, mAP 등)을 분석하고 시각화
- 현장 담당자가 이미지를 올려 보고, threshold를 조절하면서 결과를 확인할 수 있는 **웹 UI 제공**
- 불량 발생 시 알람음으로 알려주는 기능까지 포함해, 실제 공정과 비슷한 흐름 구현

---

## 2. 폴더 구조

프로젝트 루트 기준으로 주요 폴더는 다음과 같습니다.

- `app/`
  - `dashboard.py` : Streamlit 기반 대시보드 코드
  - `alert.wav` : 불량 발생 시 재생되는 짧은 알람음 (선택 사항)

- `data/`
  - `raw/`  
    - `NEU-DET/` : Roboflow에서 받은 NEU Surface Defect YOLO 포맷 데이터셋  
      - `train/` : 학습 이미지 및 라벨  
      - `valid/` : 검증 이미지 및 라벨  
      - `data.yaml` : YOLO 학습용 데이터 설정 파일
  - `processed/`  
    - 추후 전처리(예: 리사이즈, 클래스 필터링, 추가 split 등)를 적용한 결과를 저장하기 위한 폴더  
    - 현재는 비어 있어도 괜찮으며, 실험을 진행하면서 필요한 파일을 여기에 정리할 예정

- `notebooks/`
  - `01_download_dataset.ipynb` : 데이터셋 다운로드/구조 확인
  - `02_eda_neu.ipynb` : 클래스 분포, 이미지 크기, 라벨 개수 등 EDA
  - `03_train.ipynb` : YOLOv8 학습 전체 과정
  - `04_eval.ipynb` : mAP, PR/F1 Curve, Confusion Matrix 등 평가
  - `05_inference.ipynb` : 단일 이미지 추론 테스트
  - `06_retrain.ipynb` : 재학습 혹은 파라미터 변경 실험용 노트북
  - `07_dashboard.ipynb` : 대시보드 UI 프로토타입 실험

- `runs/`
  - `neu_defect/`
    - `yolov8n_v15/` : YOLOv8 학습 결과 (best.pt, 학습 로그, 각종 플롯 등)

- `requirements.txt` : 의존성 패키지 목록  
- `README.md` : 프로젝트 설명 파일

> 실제 GitHub에는 용량 문제로 `data/`와 `runs/` 전체를 올리지 않고, 예시만 남겨두는 경우가 많습니다.

---

## 3. 데이터셋 (NEU Surface Defect Dataset)

NEU-DET 데이터셋은 6개의 표면 결함 클래스로 구성됩니다.

- crazing  
- inclusion  
- patches  
- pitted_surface  
- rolled_in_scale  
- scratches  

본 프로젝트에서는 Roboflow에서 변환된 YOLO 포맷 데이터셋을 사용했으며,  
`train/` / `valid/` 구조를 그대로 가져와 학습에 활용했습니다.

---

## 4. 모델 및 학습 설정

- Framework: Ultralytics YOLOv8
- 모델: `yolov8n` (경량 버전)
- 입력 크기: 640 x 640
- Epoch: 40
- Batch size: 16
- Optimizer: AdamW
- Augmentation: YOLOv8 기본 설정 그대로 사용

학습 코드는 `notebooks/03_train.ipynb`에 정리되어 있습니다.  
학습을 실행하면 `runs/neu_defect/yolov8n_v*/` 경로에 결과가 저장됩니다.

---

## 5. 평가 결과

`notebooks/04_eval.ipynb`에서 다음과 같은 결과를 얻었습니다.

- **mAP@0.5**: 약 0.93  
- **mAP@0.5:0.95**: 약 0.44  

추가로 다음을 시각화하여 모델을 분석했습니다.

- 클래스별 Precision / Recall / F1 – Confidence Curve
- Confusion Matrix (raw, normalized)
- Bounding box 위치/크기 히트맵

이를 통해 어떤 클래스에서 오탐/미탐이 많이 발생하는지 파악했습니다.

---

## 6. Streamlit 대시보드

대시보드는 `app/dashboard.py`에 구현되어 있습니다.

### 실행 방법

```bash
pip install -r requirements.txt

# 프로젝트 루트(industrial-defect-detection) 위치에서 실행
streamlit run app/dashboard.py

주요 기능

- JPG/PNG 이미지 업로드 후, YOLOv8 모델을 이용해 결함 영역 탐지

- Confidence Threshold 조절
  - 값을 높이면 → 아주 확실한 경우에만 불량으로 표시 (보수적인 검사)
  - 값을 낮추면 → 조금만 이상해도 불량으로 표시 (민감한 검사)

- IoU Threshold (NMS) 조절
  - 여러 박스가 겹쳐 있을 때, 어느 정도 겹치면 하나로 볼지를 결정

- 클래스별 검출 개수와 평균 confidence를 표로 요약
- 불량 의심 영역이 있을 경우 경고 메시지 + 알람음(alert.wav) 재생

7. 전체 흐름

1. 프로젝트의 전체 흐름은 다음과 같습니다.
2. 데이터 다운로드 및 구조 확인 (01_download_dataset.ipynb)
3. EDA – 클래스 분포, 이미지/라벨 품질 점검 (02_eda_neu.ipynb)
4. YOLOv8 학습 (03_train.ipynb)
5. 평가 및 지표 시각화 (04_eval.ipynb)
6. 단일 이미지 추론 테스트 (05_inference.ipynb)
7. 재학습/추가 실험 (06_retrain.ipynb)
8. Streamlit 대시보드 구축 및 테스트 (07_dashboard.ipynb, app/dashboard.py)

8. 추후 개선 아이디어

- 실제 공정에서 캡처된 이미지(조명, 해상도, 노이즈)를 반영한 추가 학습
- 불량 클래스 간 데이터 불균형을 완화하기 위한 증강(Augmentation) 전략
- 일정 주기마다 새 데이터를 반영해 재학습하는 파이프라인 구축
- 현장 설비와 연동되는 API/서비스 형태로 확장

9. 참고

- Dataset: NEU Surface Defect Dataset (Roboflow 변환본 사용)
- Model: Ultralytics YOLOv8

본 레포지토리는 개인 학습 및 포트폴리오 목적으로 작성되었으며,
실제 상용 환경에서는 데이터/보안/성능 요구사항에 맞춘 추가 검토가 필요합니다.