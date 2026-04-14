import os
import sys
import shutil

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
from src.pipeline import run_pipeline

app = FastAPI(title="OCR API")


@app.get("/")
def health_check():
    return {"message": "OCR API is running"}


@app.post("/ocr")
def ocr_document(
    file: UploadFile = File(...),
    show_masked_image: bool = Form(False)
):
    os.makedirs("data/sample", exist_ok=True)

    file_name = file.filename.lower()
    file_path = os.path.join("data", "sample", file_name)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        result = run_pipeline(file_path, save_output=True)

        response = {
            "document_type": result["document_type"],
            "parsed": result["parsed"],
            "masked_text_result": result["masked_text_result"],
            "output_image_path": result["output_image_path"],
            "masked_image_path": result["masked_image_path"] if show_masked_image else None,
        }

        return JSONResponse(content=response)

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )