import cv2
import numpy as np

try:
    from .preprocessing import IMAGE_SIZE, preprocess_bgr
except ImportError:
    from preprocessing import IMAGE_SIZE, preprocess_bgr


def _lbp_histogram(gray):
    center = gray[1:-1, 1:-1]
    codes = np.zeros_like(center, dtype=np.uint8)
    neighbors = [
        gray[:-2, :-2], gray[:-2, 1:-1], gray[:-2, 2:], gray[1:-1, 2:],
        gray[2:, 2:], gray[2:, 1:-1], gray[2:, :-2], gray[1:-1, :-2],
    ]
    for index, neighbor in enumerate(neighbors):
        codes |= ((neighbor >= center).astype(np.uint8) << index)
    hist = cv2.calcHist([codes], [0], None, [32], [0, 256]).flatten()
    return hist / max(float(hist.sum()), 1.0)


def _texture_scalars(gray):
    laplacian = cv2.Laplacian(gray, cv2.CV_32F)
    return np.asarray([
        float(np.mean(gray)) / 255.0,
        float(np.std(gray)) / 255.0,
        float(np.var(laplacian)) / 10000.0,
    ], dtype=np.float32)


def extract_features(image):
    prepared = preprocess_bgr(image)
    gray = cv2.cvtColor(prepared, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(prepared, cv2.COLOR_BGR2HSV)

    hsv_hist = cv2.calcHist([hsv], [0, 1, 2], None, [8, 8, 8], [0, 180, 0, 256, 0, 256])
    hsv_hist = cv2.normalize(hsv_hist, hsv_hist).flatten()
    hog = cv2.HOGDescriptor(IMAGE_SIZE, (16, 16), (8, 8), (8, 8), 9).compute(gray).flatten()
    lbp = _lbp_histogram(gray)
    texture = _texture_scalars(gray)

    return {
        "image": prepared,
        "hsv_hist": hsv_hist.astype(np.float32),
        "hog": hog.astype(np.float32),
        "lbp": lbp.astype(np.float32),
        "texture": texture,
        "vector": np.concatenate([hsv_hist, lbp, texture, hog]).astype(np.float32),
    }
