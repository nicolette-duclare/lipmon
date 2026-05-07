from __future__ import annotations

import math
from typing import Optional

import psutil

from .models import Sample


class SystemSampler:
    def __init__(self) -> None:
        psutil.cpu_percent(interval=None)

    def sample(self) -> Sample:
        vm = psutil.virtual_memory()
        du = psutil.disk_usage("/")
        batt = psutil.sensors_battery()
        freq = psutil.cpu_freq()

        return Sample(
            cpu_percent=psutil.cpu_percent(interval=None),
            memory_percent=vm.percent,
            memory_used_gb=vm.used / (1024 ** 3),
            memory_total_gb=vm.total / (1024 ** 3),
            disk_percent=du.percent,
            temperature_c=self._temperature_c(),
            battery_percent=None if batt is None else float(batt.percent),
            battery_plugged=None if batt is None else bool(batt.power_plugged),
            battery_secsleft=None if batt is None or batt.secsleft in (psutil.POWER_TIME_UNKNOWN, psutil.POWER_TIME_UNLIMITED) else int(batt.secsleft),
            cpu_freq_mhz=None if freq is None else float(freq.current),
        )

    def _temperature_c(self) -> Optional[float]:
        try:
            temps = psutil.sensors_temperatures()
        except Exception:
            return None
        if not temps:
            return None
        candidates: list[float] = []
        for entries in temps.values():
            for entry in entries:
                current = getattr(entry, "current", None)
                if current is None or isinstance(current, float) and math.isnan(current):
                    continue
                candidates.append(float(current))
        return max(candidates) if candidates else None
