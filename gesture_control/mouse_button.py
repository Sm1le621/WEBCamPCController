"""Одна кнопка мыши, которой управляет сигнал "пальцы касаются / не касаются"."""

from typing import Callable

from . import config


class MouseButton:
    """Превращает касание пальцев в нажатие кнопки:
      * коснулись и развели  -> клик;
      * коснулись и держите  -> кнопка зажата (HOLD).

    Антиспам:
      * нажатие только на новое касание (пальцы были разведены -> свели);
      * после отпускания новое касание игнорируется CLICK_COOLDOWN_S секунд;
      * кнопка отпускается, только если пальцы разведены дольше RELEASE_DEBOUNCE_S.
    """

    MODE_UP, MODE_CLICK, MODE_HOLD = "-", "CLICK", "HOLD"

    def __init__(self, press: Callable[[], None], release: Callable[[], None]):
        self._press_fn = press
        self._release_fn = release
        self.is_down = False
        self._now = 0.0
        self._prev_active = False
        self._press_time = 0.0
        self._open_since = None     # с какого момента пальцы разведены при зажатой кнопке
        self._cooldown_until = 0.0  # до этого момента новые касания игнорируются

    @property
    def mode(self) -> str:
        if not self.is_down:
            return self.MODE_UP
        if self._now - self._press_time >= config.HOLD_DELAY_S:
            return self.MODE_HOLD
        return self.MODE_CLICK

    def update(self, active: bool, t: float) -> None:
        """active - пальцы сейчас касаются."""
        self._now = t
        if self.is_down:
            self._update_release(active, t)
        elif active and not self._prev_active and t >= self._cooldown_until:
            self._press_fn()
            self.is_down = True
            self._press_time = t
            self._open_since = None
        self._prev_active = active

    def release(self) -> None:
        """Принудительно отпустить (пауза, выход, рука пропала)."""
        if self.is_down:
            self._release_fn()
        self.is_down = False
        self._open_since = None
        # Чтобы нажать снова, пальцы нужно развести и свести заново.
        self._prev_active = True

    def _update_release(self, active: bool, t: float) -> None:
        if active:
            self._open_since = None
            return
        if self._open_since is None:
            self._open_since = t
        if t - self._open_since >= config.RELEASE_DEBOUNCE_S:
            self._release_fn()
            self.is_down = False
            # Паузу считаем с момента, когда пальцы начали расходиться, а не с фактического
            # отпускания: так задержка отпускания не "съедает" время на двойной клик.
            self._cooldown_until = self._open_since + config.CLICK_COOLDOWN_S
            self._open_since = None
