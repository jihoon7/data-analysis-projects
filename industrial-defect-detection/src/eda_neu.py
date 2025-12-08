#!/usr/bin/env python
# coding: utf-8

# In[2]:


from collections import Counter
from pathlib import Path
import cv2


def get_project_root() -> Path:
    """
    - .py 파일로 실행되면: industrial-defect-detection/ 를 반환
    - Jupyter에서 src 폴더를 작업 디렉토리로 쓰면:
      cwd가 src이면 한 단계 위(루트)를 반환
    """
    try:
        here = Path(__file__).resolve()
        return here.parents[1]
    except NameError:
        cwd = Path.cwd().resolve()
        return cwd.parent if cwd.name == "src" else cwd


PROJECT_ROOT = get_project_root()


def eda_split(split: str = "train") -> None:
    base_dir = PROJECT_ROOT / "data" / "raw" / "NEU-DET"
    img_dir = base_dir / split / "images"
    lbl_dir = base_dir / split / "labels"

    if not img_dir.exists():
        print(f"[{split}] 폴더가 없어서 건너뜁니다: {img_dir}")
        return

    img_paths = sorted(list(img_dir.glob("*.jpg")) + list(img_dir.glob("*.png")))
    print(f"[{split}] 이미지 개수: {len(img_paths)}")

    sizes: Counter[tuple[int, int]] = Counter()
    class_counts: Counter[int] = Counter()
    no_label_count = 0

    for img_path in img_paths:
        img = cv2.imread(str(img_path))
        if img is None:
            continue
        h, w = img.shape[:2]
        sizes[(w, h)] += 1

        label_path = lbl_dir / f"{img_path.stem}.txt"
        if not label_path.exists():
            no_label_count += 1
            continue

        with open(label_path, "r", encoding="utf-8") as f:
            lines = [ln.strip() for ln in f.readlines() if ln.strip()]

        if not lines:
            no_label_count += 1
            continue

        for ln in lines:
            parts = ln.split()
            if len(parts) < 5:
                continue
            cls_id = int(parts[0])
            class_counts[cls_id] += 1

    print(f"[{split}] 라벨 없는(또는 비어 있는) 이미지 수: {no_label_count}")
    print(f"[{split}] 클래스별 bbox 개수: {class_counts}")
    print(f"[{split}] 이미지 크기 상위 5개:")
    for (w, h), cnt in sizes.most_common(5):
        print(f"  {w}x{h}: {cnt}장")
    print("-" * 40)


def main():
    for split in ["train", "valid"]:
        eda_split(split)


if __name__ == "__main__":
    main()


# In[ ]:




