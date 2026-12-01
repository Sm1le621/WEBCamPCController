"""Захват кадров с веб-камеры."""

import cv2


class Camera:
    def __init__(self, index: int, width: int, height: int):
        self._cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)  # DirectShow открывается быстрее
        if not self._cap.isOpened():
            self._cap = cv2.VideoCapture(index)
        if not self._cap.isOpened():
            raise RuntimeError(f"Не удалось открыть камеру #{index}")
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

    def read(self, mirror: bool = True):
        """Возвращает кадр BGR или None, если камера не отдала кадр.
        mirror=True - зеркалим, чтобы движение руки вправо = вправо на экране."""
        ok, frame = self._cap.read()
        if not ok:
            return None
        return cv2.flip(frame, 1) if mirror else frame

    def close(self) -> None:
        self._cap.release()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
