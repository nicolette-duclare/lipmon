from __future__ import annotations

import time
from typing import Optional

from .models import BatterySession, Sample


class BatteryTracker:
    def __init__(self) -> None:
        self._start_percent: Optional[float] = None
        self._started_at: Optional[float] = None

    def update(self, sample: Sample) -> Optional[BatterySession]:
        if sample.battery_percent is None or sample.battery_plugged is None:
            self._start_percent = None
            self._started_at = None
            return None

        if sample.battery_plugged:
            self._start_percent = None
            self._started_at = None
            return BatterySession(
                start_percent=sample.battery_percent,
                current_percent=sample.battery_percent,
                elapsed_seconds=0,
                on_battery=False,
            )

        now = time.time()
        if self._start_percent is None or self._started_at is None:
            self._start_percent = sample.battery_percent
            self._started_at = now

        return BatterySession(
            start_percent=self._start_percent,
            current_percent=sample.battery_percent,
            elapsed_seconds=max(0.0, now - self._started_at),
            on_battery=True,
        )
