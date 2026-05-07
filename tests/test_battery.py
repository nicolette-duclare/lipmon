from lipmon.battery import BatteryTracker
from lipmon.models import Sample


def make_sample(percent: float | None, plugged: bool | None) -> Sample:
    return Sample(
        cpu_percent=0,
        memory_percent=0,
        memory_used_gb=0,
        memory_total_gb=0,
        disk_percent=0,
        temperature_c=None,
        battery_percent=percent,
        battery_plugged=plugged,
        battery_secsleft=None,
        cpu_freq_mhz=None,
    )


def test_battery_tracker_resets_on_ac_power():
    tracker = BatteryTracker()
    session = tracker.update(make_sample(80, False))
    assert session is not None
    session = tracker.update(make_sample(78, True))
    assert session is not None
    assert session.on_battery is False
    assert session.used_percent == 0.0
