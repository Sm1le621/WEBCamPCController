"""Распознавание жестов по точкам руки."""

import math
from dataclasses import dataclass

from .hand_tracker import Hand
from .landmarks import MIDDLE_MCP, WRIST


def _dist3(a, b) -> float:
    return math.dist((a.x, a.y, a.z), (b.x, b.y, b.z))


def touch_ratio(hand: Hand, finger_a: int, finger_b: int) -> float:
    """Расстояние между двумя точками руки, делённое на длину ладони.
    Считается по 3D-точкам, поэтому не зависит от расстояния до камеры
    и размера руки. ~0.2 - пальцы касаются, ~1 - разведены."""
    w = hand.world_landmarks
    palm = _dist3(w[WRIST], w[MIDDLE_MCP])
    if palm < 1e-6:
        return float("inf")
    return _dist3(w[finger_a], w[finger_b]) / palm


class Hysteresis:
    """Переключатель с зазором: включается ниже on_below, выключается выше off_above.
    Не даёт состоянию "дребезжать", когда значение колеблется около порога."""

    def __init__(self, on_below: float, off_above: float):
        self.on_below = on_below
        self.off_above = off_above
        self.active = False

    def update(self, value: float) -> bool:
        if self.active and value > self.off_above:
            self.active = False
        elif not self.active and value < self.on_below:
            self.active = True
        return self.active

    def reset(self) -> None:
        self.active = False


@dataclass
class TouchState:
    ratio: float    # текущее расстояние между пальцами (меньше = ближе)
    active: bool    # пальцы касаются
    on: float       # порог касания  (для отрисовки)
    off: float      # порог отпускания


class TouchDetector:
    """Касание кончиков двух пальцев (например, щипок большим и указательным)."""

    def __init__(self, finger_a: int, finger_b: int, on: float, off: float):
        self.fingers = (finger_a, finger_b)
        self._switch = Hysteresis(on, off)

    def update(self, hand: Hand) -> TouchState:
        ratio = touch_ratio(hand, *self.fingers)
        active = self._switch.update(ratio)
        return TouchState(ratio, active, self._switch.on_below, self._switch.off_above)

    def reset(self) -> None:
        self._switch.reset()
