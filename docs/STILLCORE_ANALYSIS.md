# StillCore utility analysis for lipmon MVP

## Utility value in StillCore

StillCore is useful because it combines:
- low-friction tray presence
- fast charts for "what just happened?"
- configurable polling interval
- battery-session context rather than only point-in-time battery state
- a compact dashboard instead of a heavy profiling workflow

## What transfers well to a PyQt6 MVP

The following ideas translate well cross-platform:
- tray app behavior
- summary + charts in one small window
- CPU / memory / thermal / battery history
- simple interval controls
- lightweight session tracking

## What does not transfer 1:1

StillCore is deeply tied to:
- macOS menu bar UX
- Apple Silicon telemetry
- macmon-backed SoC metrics
- AppKit / SwiftUI integration

For a Python MVP, the right move is to preserve the workflow rather than imitate the platform-specific implementation.

## Chosen MVP direction

lipmon keeps the utility pattern, but uses:
- PyQt6 for UI
- pyqtgraph for live charts
- psutil for portable metrics

That makes the MVP practical on non-macOS systems while still validating the core monitoring concept.
