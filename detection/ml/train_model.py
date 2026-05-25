import os
import numpy as np

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.utils import to_categorical

from preprocess import extract_frames
from feature_extractor import extract_features
from labels import CLASS_NAMES


DATASET_PATH = "dataset/train"

SEQUENCE_LENGTH = 20
NUM_FEATURES = 1280
NUM_CLASSES = len(CLASS_NAMES)

X = []
y = []


for label_index, class_name in enumerate(CLASS_NAMES):

    class_folder = os.path.join(
        DATASET_PATH,
        class_name
    )

    if not os.path.exists(class_folder):
        continue

    for video_name in os.listdir(class_folder):

        video_path = os.path.join(
            class_folder,
            video_name
        )

        try:

            frames = extract_frames(video_path)

            if len(frames) == 0:
                continue

            features = extract_features(frames)

            X.append(features)

            y.append(label_index)

            print(f"Processed: {video_name}")

        except Exception as e:

            print(f"Error processing {video_name}: {e}")


X = np.array(X)

y = to_categorical(y, NUM_CLASSES)


model = Sequential()

model.add(
    LSTM(
        64,
        return_sequences=False,
        input_shape=(SEQUENCE_LENGTH, NUM_FEATURES)
    )
)

model.add(Dropout(0.3))

model.add(Dense(32, activation='relu'))

model.add(Dense(NUM_CLASSES, activation='softmax'))

model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)


model.fit(
    X,
    y,
    epochs=5,
    batch_size=2
)


model.save(
    "detection/ml/models/activity_model.h5"
)

print("Model trained and saved successfully.")