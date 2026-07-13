from predict import LOW_CONFIDENCE_MESSAGE, model_status, predict_image


def get_model_status():
    return model_status()


def predict_breed_from_image(image_path):
    return predict_image(image_path)
