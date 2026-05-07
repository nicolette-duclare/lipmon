from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(slots=True)
class BatterySession:
    start_percent: float
    current_percent: float
    elapsed_seconds: float
    on_battery: bool

    @property
    def used_percent(self) -> float:
        return max(0.0, self.start_percent - self.current_percent)


@dataclass(slots=True)
class Sample:
    cpu_percent: float
    memory_percent: float
    memory_used_gb: float
    memory_total_gb: float
    disk_percent: float
    temperature_c: Optional[float]
    battery_percent: Optional[float]
    battery_plugged: Optional[bool]
    battery_secsleft: Optional[int]
    cpu_freq_mhz: Optional[float]
