"""Движение курсора за кончиком указательного пальца руки-курсора."""

from . import config
from .filters import OneEuroFilter
from .mouse import Mouse


class CursorController:
    def __init__(self, mouse: Mouse):
        self.mouse = mouse
        self._fx = OneEuroFilter(config.MIN_CUTOFF, config.BETA)
        self._fy = OneEuroFilter(config.MIN_CUTOFF, config.BETA)
        self._last_seen = float("-inf")

    def update(self, nx: float, ny: float, t: float) -> None:
        """nx, ny - кончик указательного пальца в координатах кадра (0..1)."""
        self._last_seen = t
        x, y = self._to_screen(nx, ny)
        self.mouse.move(self._fx(x, t), self._fy(y, t))

    def hand_missing(self, t: float) -> None:
        """Руки-курсора нет на кадре. Если её нет дольше HAND_LOST_GRACE_S, сбрасываем
        сглаживание: при появлении курсор сразу прыгнет к пальцу, без "шлейфа"."""
        if t - self._last_seen >= config.HAND_LOST_GRACE_S:
            self.reset()

    def reset(self) -> None:
        self._fx.reset()
        self._fy.reset()

    def _to_screen(self, nx: float, ny: float) -> tuple[float, float]:
        m = config.FRAME_MARGIN
        span = 1 - 2 * m
        sx = min(max((nx - m) / span, 0.0), 1.0)
        sy = min(max((ny - m) / span, 0.0), 1.0)
        return sx * (self.mouse.screen_w - 1), sy * (self.mouse.screen_h - 1)
