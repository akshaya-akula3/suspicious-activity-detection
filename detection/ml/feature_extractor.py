from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.models import Model
import numpy as np

base_model = MobileNetV2(
    weights='imagenet',
    include_top=False,
    pooling='avg'
)

feature_extractor = Model(
    inputs=base_model.input,
    outputs=base_model.output
)


def extract_features(frames):

    features = []

    for frame in frames:

        frame = np.expand_dims(frame, axis=0)

        feature = feature_extractor.predict(
            frame,
            verbose=0
        )

        features.append(feature[0])

    return np.array(features)