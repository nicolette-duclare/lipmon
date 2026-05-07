# lipmon

`lipmon` is a **PyQt6 MVP system monitor** inspired by [StillCore](https://github.com/homm/StillCore).

## What was borrowed from StillCore

StillCore's utility is not just “draw some graphs.” The useful parts of its design are:

- **tray-first presence** — always available, not intrusive
- **fast live charts** — useful when a machine suddenly feels hot or slow
- **adjustable update interval** — lets the user trade responsiveness vs overhead
- **battery-session awareness** — not only current battery percentage, but how battery changed over time
- **practical summary + charts together** — immediate status plus history

This PyQt6 MVP keeps those ideas, but does **not** try to clone the macOS-specific implementation.

## MVP scope

Implemented:
- PyQt6 desktop app
- system tray icon with show/hide + quit
- live charts via `pyqtgraph`
- CPU usage chart
- memory usage chart
- temperature chart (best effort, via `psutil.sensors_temperatures()`)
- battery chart + simple battery session tracker
- adjustable update interval (250 ms → 5 s)
- summary panel with CPU, memory, disk, temperature, battery, and CPU frequency

Not implemented yet:
- StillCore-style menu-bar popover UX
- chip / GPU / SoC power telemetry
- platform-specific power diagnostics
- persistence of settings/history
- pin/unpin mode
- low-overhead performance tuning beyond basic MVP care

## Why PyQt6 instead of a direct port

StillCore is macOS + Apple Silicon specific and depends on `macmon`/SwiftUI/AppKit.
A direct translation would miss the point. The useful part is the **monitoring workflow**, so this MVP rebuilds that workflow using cross-platform Python tools:

- `PyQt6` for UI
- `pyqtgraph` for charts
- `psutil` for metrics

## Run

```bash
pip install -e .
lipmon
```

## Architecture

- `lipmon.app`
  - main window
  - tray integration
  - timer/update loop
  - chart rendering
- `lipmon.sampler`
  - collects system metrics from `psutil`
- `lipmon.battery`
  - tracks a simple battery session while on battery power
- `lipmon.models`
  - dataclasses for samples and battery session state
- `lipmon.history`
  - fixed-capacity chart buffers

## Recommendation after analysis

StillCore is stronger in:
- UX polish
- platform-specific metrics depth
- menu-bar behavior
- lower-overhead design discipline

`lipmon` is currently just a **workable MVP** proving that the core utility concept translates well to PyQt6.
