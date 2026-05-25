import numpy as np

from tensorflow.keras.models import load_model

from .preprocess import extract_frames
from .feature_extractor import extract_features
from .labels import CLASS_NAMES

model = load_model(
    "detection/ml/models/activity_model.h5"
)


def predict_activity(video_path):

    frames = extract_frames(video_path)

    features = extract_features(frames)

    features = np.expand_dims(features, axis=0)

    prediction = model.predict(features)

    predicted_class = np.argmax(prediction)

    confidence = float(
        np.max(prediction)
    ) * 100

    return (
        CLASS_NAMES[predicted_class],
        confidence
    )