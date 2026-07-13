import logging
from pathlib import Path

import cv2
import numpy as np

LOGGER = logging.getLogger(__name__)

IMAGE_SIZE = (300, 300)


def read_image(image_path: str | Path) -> np.ndarray:
    path = Path(image_path)
    image = cv2.imread(str(path))
    if image is None:
        raise ValueError(f"Unsupported image: {path}")
    return image


def remove_background_and_crop(image: np.ndarray) -> np.ndarray:
    if image is None or image.size == 0:
        raise ValueError("Unsupported image.")

    height, width = image.shape[:2]
    scale = 700 / max(height, width) if max(height, width) > 700 else 1.0
    working = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale != 1.0 else image.copy()

    mask = np.zeros(working.shape[:2], dtype=np.uint8)
    h, w = working.shape[:2]
    rect = (max(1, int(w * 0.04)), max(1, int(h * 0.04)), max(2, int(w * 0.92)), max(2, int(h * 0.92)))
    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)

    try:
        cv2.grabCut(working, mask, rect, bgd_model, fgd_model, 4, cv2.GC_INIT_WITH_RECT)
        foreground = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype("uint8")
        foreground = cv2.morphologyEx(foreground, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        contours, _ = cv2.findContours(foreground, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if contours:
            contour = max(contours, key=cv2.contourArea)
            area_ratio = cv2.contourArea(contour) / float(h * w)
            if area_ratio >= 0.08:
                x, y, cw, ch = cv2.boundingRect(contour)
                pad_x = int(cw * 0.08)
                pad_y = int(ch * 0.08)
                x0 = max(0, x - pad_x)
                y0 = max(0, y - pad_y)
                x1 = min(w, x + cw + pad_x)
                y1 = min(h, y + ch + pad_y)
                cropped = working[y0:y1, x0:x1]
                if cropped.size:
                    return cropped
    except cv2.error as error:
        LOGGER.warning("GrabCut crop failed, using center crop: %s", error)

    side = min(height, width)
    y0 = (height - side) // 2
    x0 = (width - side) // 2
    return image[y0 : y0 + side, x0 : x0 + side]


def enhance_image(image: np.ndarray) -> np.ndarray:
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l_channel = clahe.apply(l_channel)
    enhanced = cv2.cvtColor(cv2.merge((l_channel, a_channel, b_channel)), cv2.COLOR_LAB2BGR)
    return cv2.bilateralFilter(enhanced, 5, 60, 60)


def preprocess_bgr(image: np.ndarray, image_size: tuple[int, int] = IMAGE_SIZE) -> np.ndarray:
    cropped = remove_background_and_crop(image)
    enhanced = enhance_image(cropped)
    resized = cv2.resize(enhanced, image_size, interpolation=cv2.INTER_AREA)
    return resized


def preprocess_image_file(image_path: str | Path, image_size: tuple[int, int] = IMAGE_SIZE) -> np.ndarray:
    bgr = read_image(image_path)
    processed = preprocess_bgr(bgr, image_size)
    rgb = cv2.cvtColor(processed, cv2.COLOR_BGR2RGB)
    return rgb.astype(np.float32)
