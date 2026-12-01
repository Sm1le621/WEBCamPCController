"""Распределение рук по ролям: одна водит курсор, другая нажимает кнопки."""

from . import config
from .hand_tracker import Hand
from .landmarks import WRIST


def _is_cursor_hand(hand: Hand) -> bool:
    return (hand.label == config.CURSOR_HAND) != config.SWAP_HANDS


def assign_roles(hands: list[Hand]) -> tuple[Hand | None, Hand | None]:
    """Возвращает (рука курсора, рука кликов); любой из элементов может быть None."""
    if len(hands) >= 2 and _is_cursor_hand(hands[0]) == _is_cursor_hand(hands[1]):
        # Модель приписала обеим рукам одну и ту же сторону - решаем по положению
        # в (зеркальном) кадре: правая рука пользователя - справа.
        right, left = sorted(hands[:2], key=lambda h: h.landmarks[WRIST].x, reverse=True)
        if (config.CURSOR_HAND == "Right") != config.SWAP_HANDS:
            return right, left
        return left, right

    cursor = next((h for h in hands if _is_cursor_hand(h)), None)
    click = next((h for h in hands if not _is_cursor_hand(h)), None)
    return cursor, click
