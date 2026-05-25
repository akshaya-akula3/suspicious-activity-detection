import cv2
import numpy as np

IMG_SIZE = 224
SEQUENCE_LENGTH = 20


def extract_frames(video_path):

    frames = []

    cap = cv2.VideoCapture(video_path)

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    skip_frames = max(total_frames // SEQUENCE_LENGTH, 1)

    for i in range(SEQUENCE_LENGTH):

        cap.set(cv2.CAP_PROP_POS_FRAMES, i * skip_frames)

        success, frame = cap.read()

        if not success:
            break

        frame = cv2.resize(frame, (IMG_SIZE, IMG_SIZE))

        frame = frame / 255.0

        frames.append(frame)

    cap.release()

    frames = np.array(frames)

    return frames