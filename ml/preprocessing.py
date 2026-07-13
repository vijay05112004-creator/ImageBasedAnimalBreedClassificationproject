from pathlib import Path

import cv2
import numpy as np

IMAGE_SIZE = (224, 224)


def preprocess_bgr(image):
    resized = cv2.resize(image, IMAGE_SIZE, interpolation=cv2.INTER_AREA)
    denoised = cv2.fastNlMeansDenoisingColored(resized, None, 7, 7, 7, 21)

    lab = cv2.cvtColor(denoised, cv2.COLOR_BGR2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(8, 8))
    l_channel = clahe.apply(l_channel)
    clahe_image = cv2.cvtColor(cv2.merge((l_channel, a_channel, b_channel)), cv2.COLOR_LAB2BGR)

    ycrcb = cv2.cvtColor(clahe_image, cv2.COLOR_BGR2YCrCb)
    y_channel, cr_channel, cb_channel = cv2.split(ycrcb)
    y_channel = cv2.equalizeHist(y_channel)
    equalized = cv2.cvtColor(cv2.merge((y_channel, cr_channel, cb_channel)), cv2.COLOR_YCrCb2BGR)

    blurred = cv2.GaussianBlur(equalized, (3, 3), 0)
    hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)
    hsv[:, :, 1] = cv2.normalize(hsv[:, :, 1], None, 0, 255, cv2.NORM_MINMAX)
    hsv[:, :, 2] = cv2.normalize(hsv[:, :, 2], None, 0, 255, cv2.NORM_MINMAX)
    normalized = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    background = cv2.GaussianBlur(normalized, (0, 0), 11)
    enhanced = cv2.addWeighted(normalized, 1.3, background, -0.3, 8)
    return cv2.normalize(enhanced, None, 0, 255, cv2.NORM_MINMAX)


def read_preprocessed_rgb(image_path):
    image = cv2.imread(str(Path(image_path)))
    if image is None:
        raise ValueError("Unsupported image.")
    return cv2.cvtColor(preprocess_bgr(image), cv2.COLOR_BGR2RGB)


def normalize_pixels(rgb_image):
    return rgb_image.astype(np.float32) / 255.0
