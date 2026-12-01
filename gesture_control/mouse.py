"""Низкоуровневое управление мышью через WinAPI (только Windows)."""

import ctypes

_user32 = ctypes.windll.user32

_MOUSEEVENTF_LEFTDOWN = 0x0002
_MOUSEEVENTF_LEFTUP = 0x0004
_MOUSEEVENTF_RIGHTDOWN = 0x0008
_MOUSEEVENTF_RIGHTUP = 0x0010


class Mouse:
    def __init__(self):
        try:
            # Реальные пиксели экрана, а не масштабированные (важно при масштабе 125%/150%).
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            _user32.SetProcessDPIAware()
        self.screen_w = _user32.GetSystemMetrics(0)
        self.screen_h = _user32.GetSystemMetrics(1)

    def move(self, x: float, y: float) -> None:
        x = min(max(int(round(x)), 0), self.screen_w - 1)
        y = min(max(int(round(y)), 0), self.screen_h - 1)
        _user32.SetCursorPos(x, y)

    def left_down(self) -> None:
        _user32.mouse_event(_MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)

    def left_up(self) -> None:
        _user32.mouse_event(_MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)

    def right_down(self) -> None:
        _user32.mouse_event(_MOUSEEVENTF_RIGHTDOWN, 0, 0, 0, 0)

    def right_up(self) -> None:
        _user32.mouse_event(_MOUSEEVENTF_RIGHTUP, 0, 0, 0, 0)
