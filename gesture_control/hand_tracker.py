"""Распознавание рук на кадре (обёртка над MediaPipe Hand Landmarker)."""

import urllib.request
from dataclasses import dataclass
from pathlib import Path

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_tasks
from mediapipe.tasks.python import vision

from . import config


@dataclass
class Hand:
    landmarks: list        # 21 точка в координатах кадра: x, y в диапазоне 0..1
    world_landmarks: list  # те же точки в 3D, в метрах (не зависят от расстояния до камеры)
    label: str             # "Left" / "Right" - какая это рука
    score: float           # уверенность в label


def _ensure_model(path: Path) -> None:
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    print("Скачиваю модель распознавания руки (~7 МБ)...")
    tmp = path.with_suffix(".part")
    urllib.request.urlretrieve(config.MODEL_URL, tmp)
    tmp.replace(path)
    print("Готово:", path)


class HandTracker:
    def __init__(self, num_hands: int = 2):
        _ensure_model(config.MODEL_PATH)
        options = vision.HandLandmarkerOptions(
            base_options=mp_tasks.BaseOptions(model_asset_path=str(config.MODEL_PATH)),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=num_hands,
            min_hand_detection_confidence=config.MIN_DETECTION_CONFIDENCE,
            min_hand_presence_confidence=config.MIN_PRESENCE_CONFIDENCE,
            min_tracking_confidence=config.MIN_TRACKING_CONFIDENCE,
        )
        self._landmarker = vision.HandLandmarker.create_from_options(options)
        self._last_ts_ms = -1

    def process(self, frame_bgr, t: float) -> list[Hand]:
        """Ищет руки на (зеркальном) кадре. t - время кадра в секундах (time.monotonic())."""
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        ts_ms = max(int(t * 1000), self._last_ts_ms + 1)  # метки времени должны строго расти
        self._last_ts_ms = ts_ms

        result = self._landmarker.detect_for_video(
            mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), ts_ms
        )
        hands = []
        for landmarks, world, handedness in zip(
            result.hand_landmarks, result.hand_world_landmarks, result.handedness
        ):
            category = handedness[0]
            hands.append(Hand(landmarks, world, category.category_name, category.score))
        return hands

    def close(self) -> None:
        self._landmarker.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
