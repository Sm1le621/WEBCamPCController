"""Окно превью: картинка с камеры, скелеты рук и состояние программы."""

import cv2

from . import config
from .gestures import TouchState
from .hand_tracker import Hand
from .landmarks import HAND_CONNECTIONS, INDEX_TIP, WRIST

GREEN = (0, 200, 0)
RED = (0, 0, 255)
YELLOW = (0, 220, 255)
ORANGE = (0, 128, 255)
CYAN = (255, 200, 0)
GRAY = (200, 200, 200)
WHITE = (255, 255, 255)
FONT = cv2.FONT_HERSHEY_SIMPLEX


def _to_px(frame, hand: Hand) -> list[tuple[int, int]]:
    h, w = frame.shape[:2]
    return [(int(p.x * w), int(p.y * h)) for p in hand.landmarks]


class Overlay:
    def __init__(self, name: str = config.WINDOW_NAME):
        self.name = name
        cv2.namedWindow(name)
        cv2.setWindowProperty(name, cv2.WND_PROP_TOPMOST, 1)  # окно поверх остальных

    # ------------------------------ руки ------------------------------

    def _draw_skeleton(self, frame, pts, title: str, color) -> None:
        for a, b in HAND_CONNECTIONS:
            cv2.line(frame, pts[a], pts[b], GRAY, 2)
        for p in pts:
            cv2.circle(frame, p, 3, ORANGE, -1)
        wx, wy = pts[WRIST]
        cv2.putText(frame, title, (wx - 30, wy + 25), FONT, 0.6, color, 2)

    def draw_cursor_hand(self, frame, hand: Hand) -> None:
        pts = _to_px(frame, hand)
        self._draw_skeleton(frame, pts, "MOUSE", RED)
        cv2.circle(frame, pts[INDEX_TIP], 10, RED, 2)

    def draw_click_hand(self, frame, hand: Hand,
                        lmb: TouchState | None, rmb: TouchState | None) -> None:
        pts = _to_px(frame, hand)
        self._draw_skeleton(frame, pts, "CLICK", CYAN)
        for (a, b), state in ((config.LMB_FINGERS, lmb), (config.RMB_FINGERS, rmb)):
            if state is not None:
                cv2.line(frame, pts[a], pts[b], GREEN if state.active else YELLOW, 2)

    def draw_unknown_hand(self, frame, hand: Hand) -> None:
        self._draw_skeleton(frame, _to_px(frame, hand), "?", GRAY)

    # ------------------------------ статус ------------------------------

    def draw_status(self, frame, paused: bool, lmb_mode: str, rmb_mode: str, fps: float,
                    lmb: TouchState | None, rmb: TouchState | None) -> None:
        h, w = frame.shape[:2]

        # Рабочая зона руки-курсора: палец внутри рамки = весь экран.
        m = config.FRAME_MARGIN
        cv2.rectangle(frame, (int(m * w), int(m * h)), (int((1 - m) * w), int((1 - m) * h)), GREEN, 1)

        if paused:
            cv2.putText(frame, "PAUSED (space)", (10, 25), FONT, 0.7, RED, 2)
        else:
            for i, (name, mode) in enumerate((("LMB", lmb_mode), ("RMB", rmb_mode))):
                color = GREEN if mode == "-" else YELLOW
                cv2.putText(frame, f"{name}: {mode}", (10 + i * 150, 25), FONT, 0.7, color, 2)
        cv2.putText(frame, f"{fps:4.1f} FPS", (w - 110, 25), FONT, 0.6, WHITE, 1)

        self._draw_touch_bar(frame, "L", lmb, h - 50)
        self._draw_touch_bar(frame, "R", rmb, h - 25)

    def _draw_touch_bar(self, frame, name: str, state: TouchState | None, y0: int) -> None:
        """Полоска расстояния между пальцами с порогами нажатия (зелёный) и отпускания
        (красный) - для настройки *_ON / *_OFF в config.py."""
        x0, bw, bh = 30, 200, 12
        cv2.putText(frame, name, (10, y0 + bh), FONT, 0.5, WHITE, 1)
        cv2.rectangle(frame, (x0, y0), (x0 + bw, y0 + bh), GRAY, 1)
        if state is None:
            return
        fill = int(min(state.ratio, 1.0) * bw)  # шкала 0..1
        cv2.rectangle(frame, (x0, y0), (x0 + fill, y0 + bh), GREEN if state.active else YELLOW, -1)
        for threshold, color in ((state.on, GREEN), (state.off, RED)):
            tx = x0 + int(threshold * bw)
            cv2.line(frame, (tx, y0 - 4), (tx, y0 + bh + 4), color, 2)
        cv2.putText(frame, f"{state.ratio:.2f}", (x0 + bw + 10, y0 + bh), FONT, 0.5, WHITE, 1)

    # ------------------------------ окно ------------------------------

    def show(self, frame) -> int:
        """Показывает кадр и возвращает код нажатой клавиши (или -1)."""
        cv2.imshow(self.name, frame)
        return cv2.waitKey(1) & 0xFF

    def is_closed(self) -> bool:
        return cv2.getWindowProperty(self.name, cv2.WND_PROP_VISIBLE) < 1

    def close(self) -> None:
        cv2.destroyAllWindows()
