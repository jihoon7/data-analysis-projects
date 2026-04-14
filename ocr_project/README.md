# 카드 / 신분증 OCR 인식 시스템

## 📌 프로젝트 개요

카드 및 신분증 이미지를 업로드하면 OCR을 통해 주요 정보를 추출하고, 민감정보를 마스킹 처리하는 시스템입니다.

Streamlit을 이용한 데모 UI와 FastAPI 기반 OCR API를 분리하여, 실제 서비스 구조를 고려한 형태로 구현했습니다.

---

## 🚀 주요 기능

* 카드 / 신분증 이미지 OCR
* 카드번호, 만료일, 주민번호 등 주요 정보 추출
* 민감정보 마스킹

  * 텍스트 마스킹 (중간값 숨김)
  * 이미지 마스킹 (실제 영역 가림)
* Streamlit 기반 웹 데모
* FastAPI 기반 OCR API 서버

---

## 🧠 처리 흐름

```text
이미지 입력
→ 전처리 (OpenCV)
→ OCR (EasyOCR)
→ 후처리 (정규식 기반 파싱)
→ 민감정보 마스킹
→ 결과 반환
```

---

## 🏗 시스템 구조

```text
[Streamlit UI]
        ↓
   (HTTP 요청)
        ↓
[FastAPI 서버]
        ↓
   OCR Pipeline 실행
        ↓
   JSON 결과 반환
```

* Streamlit: 사용자 인터페이스 (UI)
* FastAPI: OCR 기능을 제공하는 API 서버

---

## 🛠 기술 스택

* Python
* OpenCV
* EasyOCR
* FastAPI
* Streamlit

---

## 📁 프로젝트 구조

```text
ocr_project/
│
├── app/
│   └── streamlit_app.py
│
├── api/
│   └── main.py
│
├── src/
│   ├── pipeline.py
│   ├── masking.py
│   ├── preprocess.py
│   ├── postprocess.py
│   ├── detector.py
│   └── ocr_engine.py
│
├── data/
│   ├── sample/
│   └── output/
│
├── requirements.txt
└── README.md
```

---

## ▶ 실행 방법

### 1. 패키지 설치

```bash
pip install -r requirements.txt
```

---

### 2. FastAPI 실행

```bash
uvicorn api.main:app --reload
```

접속:
http://127.0.0.1:8000/docs

---

### 3. Streamlit 실행

```bash
streamlit run app/streamlit_app.py
```

---

## 💡 구현 포인트

* 구조화된 문서(카드, 신분증)는 YOLO 없이 OCR + 후처리로 처리
* OCR 결과를 그대로 사용하지 않고 필요한 값만 추출
* 민감정보를 텍스트와 이미지에서 각각 분리하여 마스킹
* UI와 OCR 로직을 FastAPI로 분리하여 확장 가능한 구조 설계

---

## ⚠ 한계 및 개선 방향

* 다양한 촬영 환경에 대한 대응 부족
* OCR 오인식에 대한 추가 보정 필요
* YOLO 기반 문서 영역 검출 추가 가능
* GPU 환경에서 성능 개선 가능

