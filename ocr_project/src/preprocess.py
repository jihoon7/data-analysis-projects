import cv2
import numpy as np


def resize_image(image: np.ndarray, max_width: int = 1200) -> np.ndarray:
    h, w = image.shape[:2]
    if w <= max_width:
        return image

    ratio = max_width / w
    new_size = (int(w * ratio), int(h * ratio))
    return cv2.resize(image, new_size)


def to_grayscale(image: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


def denoise_image(gray: np.ndarray) -> np.ndarray:
    return cv2.GaussianBlur(gray, (3, 3), 0)


def threshold_image(gray: np.ndarray) -> np.ndarray:
    return cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        10,
    )


def preprocess_for_ocr(image: np.ndarray) -> np.ndarray:
    image = resize_image(image)
    gray = to_grayscale(image)
    blur = denoise_image(gray)
    binary = threshold_image(blur)
    return binary