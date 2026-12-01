"""Кнопки мыши жестами руки-кликера: ЛКМ и ПКМ касаниями пальцев."""

from . import config
from .gestures import TouchDetector, TouchState
from .hand_tracker import Hand
from .mouse import Mouse
from .mouse_button import MouseButton


class ClickController:
    def __init__(self, mouse: Mouse):
        self.left = MouseButton(mouse.left_down, mouse.left_up)
        self.right = MouseButton(mouse.right_down, mouse.right_up)
        self._lmb = TouchDetector(*config.LMB_FINGERS, config.LMB_ON, config.LMB_OFF)
        self._rmb = TouchDetector(*config.RMB_FINGERS, config.RMB_ON, config.RMB_OFF)
        self.lmb_state: TouchState | None = None  # для отрисовки
        self.rmb_state: TouchState | None = None
        self._last_seen = float("-inf")

    def update(self, hand: Hand, t: float) -> None:
        self._last_seen = t
        self.lmb_state = self._lmb.update(hand)
        self.rmb_state = self._rmb.update(hand)
        # Пока зажата одна кнопка, вторая не нажимается - чтобы не было случайных
        # одновременных ЛКМ + ПКМ.
        self.left.update(self.lmb_state.active and not self.right.is_down, t)
        self.right.update(self.rmb_state.active and not self.left.is_down, t)

    def hand_missing(self, t: float) -> None:
        """Руки-кликера нет на кадре. Кнопки отпускаются, только если её нет
        дольше HAND_LOST_GRACE_S (кратковременные потери распознавания не страшны)."""
        self.lmb_state = self.rmb_state = None
        if t - self._last_seen >= config.HAND_LOST_GRACE_S:
            self.reset()

    def reset(self) -> None:
        """Отпустить все кнопки (пауза, выход)."""
        self.left.release()
        self.right.release()
        self._lmb.reset()
        self._rmb.reset()
        self.lmb_state = self.rmb_state = None
