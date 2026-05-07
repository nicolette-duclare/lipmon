from __future__ import annotations

from collections import deque
from typing import Deque


class HistoryBuffer:
    def __init__(self, capacity: int = 180) -> None:
        self.capacity = capacity
        self.values: Deque[float] = deque(maxlen=capacity)

    def append(self, value: float) -> None:
        self.values.append(value)

    def as_list(self) -> list[float]:
        return list(self.values)
