import os
import requests
import streamlit as st

st.set_page_config(page_title="OCR Demo", layout="centered")
st.title("카드 / 신분증 OCR 데모")

uploaded_file = st.file_uploader("이미지를 업로드하세요", type=["jpg", "jpeg", "png"])
show_masked_image = st.checkbox("마스킹 이미지 보기", value=False)

API_URL = "http://127.0.0.1:8000/ocr"

if uploaded_file is not None:
    files = {
        "file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)
    }

    data = {
        "show_masked_image": str(show_masked_image).lower()
    }

    response = requests.post(API_URL, files=files, data=data)

    if response.status_code == 200:
        result = response.json()

        document_type = result["document_type"]
        parsed_result = result["parsed"]
        masked_text_result = result["masked_text_result"]

        display_image_path = (
            result["masked_image_path"] if show_masked_image and result["masked_image_path"]
            else result["output_image_path"]
        )

        if display_image_path and os.path.exists(display_image_path):
            st.image(display_image_path, caption="업로드 이미지", use_container_width=True)

        st.subheader("인식 결과")

        if document_type == "card":
            display_card_number = (
                masked_text_result.get("card_number") if show_masked_image
                else parsed_result.get("card_number")
            )
            st.write(f"**카드번호**: {display_card_number}")
            st.write(f"**만료일**: {parsed_result.get('expiry_date')}")

        elif document_type == "id":
            display_id_number = (
                masked_text_result.get("id_number") if show_masked_image
                else parsed_result.get("id_number")
            )
            st.write(f"**이름**: {parsed_result.get('name')}")
            st.write(f"**주민번호**: {display_id_number}")
            st.write(f"**생년월일**: {parsed_result.get('birth_date')}")

        else:
            st.json(parsed_result)

    else:
        st.error("API 요청 중 오류가 발생했습니다.")
        st.write(response.text)