from __future__ import annotations

import sys
from dataclasses import dataclass

import pyqtgraph as pg
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QAction, QGuiApplication, QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMenu,
    QPushButton,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

from .battery import BatteryTracker
from .history import HistoryBuffer
from .models import BatterySession, Sample
from .sampler import SystemSampler


@dataclass(slots=True)
class ChartSet:
    plot: pg.PlotWidget
    curve: pg.PlotDataItem
    history: HistoryBuffer


class LipmonWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("lipmon")
        self.resize(980, 700)

        self.sampler = SystemSampler()
        self.battery_tracker = BatteryTracker()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)

        self.interval_box = QComboBox()
        self.interval_box.addItem("250 ms", 250)
        self.interval_box.addItem("500 ms", 500)
        self.interval_box.addItem("1 s", 1000)
        self.interval_box.addItem("2 s", 2000)
        self.interval_box.addItem("5 s", 5000)
        self.interval_box.setCurrentIndex(3)
        self.interval_box.currentIndexChanged.connect(self._apply_interval)

        self.summary = {
            "cpu": QLabel("-"),
            "mem": QLabel("-"),
            "disk": QLabel("-"),
            "temp": QLabel("-"),
            "batt": QLabel("-"),
            "freq": QLabel("-"),
            "session": QLabel("-"),
        }

        self.charts = self._build_charts()
        self._build_ui()
        self._apply_interval()
        self.refresh()

    def _build_ui(self) -> None:
        central = QWidget()
        layout = QVBoxLayout(central)

        top = QHBoxLayout()
        top.addWidget(QLabel("Update interval:"))
        top.addWidget(self.interval_box)
        top.addStretch(1)
        refresh_button = QPushButton("Refresh now")
        refresh_button.clicked.connect(self.refresh)
        top.addWidget(refresh_button)
        layout.addLayout(top)

        summary_group = QGroupBox("Summary")
        form = QFormLayout(summary_group)
        form.addRow("CPU", self.summary["cpu"])
        form.addRow("Memory", self.summary["mem"])
        form.addRow("Disk", self.summary["disk"])
        form.addRow("Temperature", self.summary["temp"])
        form.addRow("Battery", self.summary["batt"])
        form.addRow("CPU frequency", self.summary["freq"])
        form.addRow("Battery session", self.summary["session"])
        layout.addWidget(summary_group)

        grid = QGridLayout()
        grid.addWidget(self.charts["cpu"].plot, 0, 0)
        grid.addWidget(self.charts["memory"].plot, 0, 1)
        grid.addWidget(self.charts["temperature"].plot, 1, 0)
        grid.addWidget(self.charts["battery"].plot, 1, 1)
        layout.addLayout(grid)

        self.setCentralWidget(central)

    def _build_charts(self) -> dict[str, ChartSet]:
        pg.setConfigOptions(antialias=True, background="#111827", foreground="#e5e7eb")
        specs = {
            "cpu": ("CPU %", "#60a5fa", 100),
            "memory": ("Memory %", "#34d399", 100),
            "temperature": ("Temperature °C", "#f59e0b", None),
            "battery": ("Battery %", "#f472b6", 100),
        }
        charts: dict[str, ChartSet] = {}
        for key, (title, color, y_max) in specs.items():
            plot = pg.PlotWidget(title=title)
            plot.showGrid(x=True, y=True, alpha=0.25)
            plot.setMenuEnabled(False)
            plot.setMouseEnabled(x=False, y=False)
            if y_max is not None:
                plot.setYRange(0, y_max)
            curve = plot.plot(pen=pg.mkPen(color=color, width=2))
            charts[key] = ChartSet(plot=plot, curve=curve, history=HistoryBuffer())
        return charts

    def _apply_interval(self) -> None:
        self.timer.start(int(self.interval_box.currentData()))

    def refresh(self) -> None:
        sample = self.sampler.sample()
        session = self.battery_tracker.update(sample)
        self._update_summary(sample, session)
        self._update_charts(sample)

    def _update_summary(self, sample: Sample, session: BatterySession | None) -> None:
        self.summary["cpu"].setText(f"{sample.cpu_percent:.1f}%")
        self.summary["mem"].setText(f"{sample.memory_percent:.1f}% ({sample.memory_used_gb:.1f}/{sample.memory_total_gb:.1f} GiB)")
        self.summary["disk"].setText(f"{sample.disk_percent:.1f}%")
        self.summary["temp"].setText("-" if sample.temperature_c is None else f"{sample.temperature_c:.1f} °C")
        if sample.battery_percent is None:
            self.summary["batt"].setText("No battery")
        else:
            power = "charging" if sample.battery_plugged else "battery"
            self.summary["batt"].setText(f"{sample.battery_percent:.1f}% ({power})")
        self.summary["freq"].setText("-" if sample.cpu_freq_mhz is None else f"{sample.cpu_freq_mhz:.0f} MHz")
        self.summary["session"].setText(self._format_session(session))

    def _format_session(self, session: BatterySession | None) -> str:
        if session is None:
            return "No battery data"
        if not session.on_battery:
            return "On AC power"
        hours = int(session.elapsed_seconds) // 3600
        minutes = (int(session.elapsed_seconds) % 3600) // 60
        return f"{session.used_percent:.1f}% used over {hours:d}h {minutes:02d}m"

    def _update_charts(self, sample: Sample) -> None:
        self._push_chart("cpu", sample.cpu_percent)
        self._push_chart("memory", sample.memory_percent)
        self._push_chart("temperature", sample.temperature_c or 0.0)
        self._push_chart("battery", sample.battery_percent or 0.0)

    def _push_chart(self, key: str, value: float) -> None:
        chart = self.charts[key]
        chart.history.append(value)
        values = chart.history.as_list()
        chart.curve.setData(list(range(len(values))), values)
        if key == "temperature" and values:
            chart.plot.setYRange(0, max(100, max(values) + 5))


class LipmonApplication(QApplication):
    def __init__(self, argv: list[str]) -> None:
        super().__init__(argv)
        self.setApplicationName("lipmon")
        self.window = LipmonWindow()
        self.tray = self._create_tray()
        self.window.show()

    def _create_tray(self) -> QSystemTrayIcon:
        tray = QSystemTrayIcon(self)
        icon = self.style().standardIcon(self.style().StandardPixmap.SP_ComputerIcon)
        tray.setIcon(icon)
        tray.setToolTip("lipmon")
        menu = QMenu()
        show_action = QAction("Show", self)
        show_action.triggered.connect(self._show_window)
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self.quit)
        menu.addAction(show_action)
        menu.addSeparator()
        menu.addAction(quit_action)
        tray.setContextMenu(menu)
        tray.activated.connect(self._on_tray_activated)
        tray.show()
        return tray

    def _show_window(self) -> None:
        self.window.show()
        self.window.raise_()
        self.window.activateWindow()

    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            if self.window.isVisible():
                self.window.hide()
            else:
                self._show_window()


def main() -> int:
    if QSystemTrayIcon.isSystemTrayAvailable() is False:
        QGuiApplication.setQuitOnLastWindowClosed(True)
    app = LipmonApplication(sys.argv)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
