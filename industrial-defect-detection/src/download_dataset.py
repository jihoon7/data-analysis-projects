#!/usr/bin/env python
# coding: utf-8

# In[1]:


import subprocess
from pathlib import Path

try:
    PROJECT_ROOT = Path(__file__).resolve().parents[1]
except NameError:
    PROJECT_ROOT = Path.cwd()   # 노트북이면 여기 기준

def main():
    data_dir = PROJECT_ROOT / "data" / "raw"
    data_dir.mkdir(parents=True, exist_ok=True)

    zip_path = data_dir / "NEU-DET.zip"

    if not zip_path.exists():
        print("[INFO] Kaggle에서 NEU-DET 데이터셋 다운로드 중...")
        cmd = [
            "kaggle",
            "datasets",
            "download",
            "-d",
            "fsteinmetz/neu-surface-defect-database-yolo-format",
            "-p",
            str(data_dir),
            "-f",
            "NEU-DET.zip",
        ]
        subprocess.run(cmd, check=True)
    else:
        print(f"[INFO] 이미 zip 파일이 있습니다: {zip_path}")

    print("[INFO] 압축 해제 중...")
    subprocess.run(["unzip", "-o", str(zip_path), "-d", str(data_dir)], check=True)

    print("[DONE] data/raw/NEU-DET 아래에 데이터가 준비되었습니다.")


if __name__ == "__main__":
    main()


# In[ ]:




