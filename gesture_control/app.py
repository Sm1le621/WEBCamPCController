"""Главный цикл: камера -> руки -> роли рук -> курсор и кнопки -> окно."""

import time

from . import config
from .camera import Camera
from .click_controller import ClickController
from .cursor_controller import CursorController
from .hand_roles import assign_roles
from .hand_tracker import HandTracker
from .landmarks import INDEX_TIP
from .mouse import Mouse
from .overlay import Overlay

KEY_ESC = 27


class FpsCounter:
    def __init__(self, period: float = 0.5):
        self.period = period
        self.fps = 0.0
        self._t0 = time.monotonic()
        self._frames = 0

    def tick(self, t: float) -> float:
        self._frames += 1
        if t - self._t0 >= self.period:
            self.fps = self._frames / (t - self._t0)
            self._t0, self._frames = t, 0
        return self.fps


def run() -> None:
    mouse = Mouse()
    cursor = CursorController(mouse)
    clicks = ClickController(mouse)
    fps = FpsCounter()
    paused = False

    cursor_side = "правой" if config.CURSOR_HAND == "Right" else "левой"
    print(f"Экран: {mouse.screen_w}x{mouse.screen_h}.\n"
          f"Курсор - указательный палец {cursor_side} руки. Другая рука: "
          "большой + указательный = ЛКМ, указательный + средний = ПКМ.\n"
          "Пробел - пауза, Q/Esc - выход.")

    with Camera(config.CAMERA_INDEX, config.FRAME_W, config.FRAME_H) as camera, \
            HandTracker(num_hands=2) as tracker:
        overlay = Overlay()
        try:
            while True:
                frame = camera.read()
                if frame is None:
                    print("Камера не отдаёт кадры")
                    break

                t = time.monotonic()
                hands = tracker.process(frame, t)
                cursor_hand, click_hand = assign_roles(hands)

                if not paused:
                    if cursor_hand is not None:
                        tip = cursor_hand.landmarks[INDEX_TIP]
                        cursor.update(tip.x, tip.y, t)
                    else:
                        cursor.hand_missing(t)

                    if click_hand is not None:
                        clicks.update(click_hand, t)
                    else:
                        clicks.hand_missing(t)

                for hand in hands:
                    if hand is cursor_hand:
                        overlay.draw_cursor_hand(frame, hand)
                    elif hand is click_hand:
                        overlay.draw_click_hand(frame, hand, clicks.lmb_state, clicks.rmb_state)
                    else:
                        overlay.draw_unknown_hand(frame, hand)

                overlay.draw_status(frame, paused, clicks.left.mode, clicks.right.mode,
                                    fps.tick(t), clicks.lmb_state, clicks.rmb_state)
                key = overlay.show(frame)

                if key in (KEY_ESC, ord("q")) or overlay.is_closed():
                    break
                if key == ord(" "):
                    paused = not paused
                    clicks.reset()
                    cursor.reset()
        finally:
            clicks.reset()  # никогда не оставляем кнопки мыши зажатыми
            overlay.close()
