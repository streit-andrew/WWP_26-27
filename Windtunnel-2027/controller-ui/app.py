#!/usr/bin/env python3
"""Wind tunnel operator interface.

The hardware layer is intentionally simulated in this first version. Replace
WindTunnelModel with the real sensor and motor-controller integration later.
"""

from __future__ import annotations

import struct
import threading
import time
import tkinter as tk
from collections import deque
from dataclasses import dataclass
from datetime import datetime

import serial


BG = "#07111f"
PANEL = "#102033"
PANEL_ALT = "#162a41"
TEXT = "#f2f7fb"
MUTED = "#8fa8bd"
CYAN = "#25d0e8"
GREEN = "#34d399"
AMBER = "#fbbf24"
RED = "#fb4f5d"


@dataclass
class WindTunnelModel:
    running: bool = False
    target_speed: float = 20.0
    airspeed: float = 0.0
    temperature: float | None = None
    motor_output: float = 0.0

    def update(self) -> None:
        # Motor output remains simulated until the motor controller is mapped.
        desired = self.target_speed / 40.0 * 100.0 if self.running else 0.0
        self.motor_output += (desired - self.motor_output) * 0.08


class PCE423Reader:
    """Continuously reads PCE-423 measurement frames from its CP2102 cable."""

    HEADER = b"\xaa\xbb"
    FRAME_SIZE = 31

    def __init__(self, port: str = "/dev/serial/by-id/usb-Silicon_Labs_CP2102_USB_to_UART_Bridge_Controller_0001-if00-port0"):
        self.port = port
        self.airspeed: float | None = None
        self.temperature: float | None = None
        self.last_update = 0.0
        self.error = "Waiting for meter"
        self._has_announced = False
        self._lock = threading.Lock()
        threading.Thread(target=self._run, name="pce423-reader", daemon=True).start()

    def snapshot(self) -> tuple[float | None, float | None, float, str]:
        with self._lock:
            return self.airspeed, self.temperature, self.last_update, self.error

    def _run(self) -> None:
        while True:
            try:
                with serial.Serial(self.port, 9600, bytesize=8, parity="N",
                                   stopbits=1, timeout=0.5) as meter:
                    meter.reset_input_buffer()
                    with self._lock:
                        self.error = "Waiting for data"
                    self._read_frames(meter)
            except (OSError, serial.SerialException) as exc:
                with self._lock:
                    self.error = f"Meter unavailable: {exc}"
                time.sleep(2)

    def _read_frames(self, meter: serial.Serial) -> None:
        buffer = bytearray()
        while True:
            chunk = meter.read(128)
            if chunk:
                buffer.extend(chunk)
            while True:
                start = buffer.find(self.HEADER)
                if start < 0:
                    buffer[:] = buffer[-1:]
                    break
                if start:
                    del buffer[:start]
                if len(buffer) < self.FRAME_SIZE:
                    break
                frame = bytes(buffer[:self.FRAME_SIZE])
                airspeed, temperature = struct.unpack_from("<ff", frame, 2)
                if 0.0 <= airspeed <= 50.0 and -20.0 <= temperature <= 80.0:
                    del buffer[:self.FRAME_SIZE]
                    with self._lock:
                        self.airspeed = airspeed
                        self.temperature = temperature
                        self.last_update = time.monotonic()
                        self.error = ""
                    if not self._has_announced:
                        print(f"PCE-423 live: {airspeed:.3f} m/s, {temperature:.2f} C", flush=True)
                        self._has_announced = True
                else:
                    del buffer[0]


class MetricCard(tk.Frame):
    def __init__(self, parent: tk.Widget, title: str, unit: str, color: str = CYAN):
        super().__init__(parent, bg=PANEL, highlightthickness=1, highlightbackground="#203a53")
        tk.Label(self, text=title.upper(), bg=PANEL, fg=MUTED,
                 font=("DejaVu Sans", 12, "bold")).pack(anchor="w", padx=20, pady=(18, 6))
        row = tk.Frame(self, bg=PANEL)
        row.pack(fill="both", expand=True, padx=20, pady=(0, 18))
        self.value = tk.Label(row, text="--", bg=PANEL, fg=color,
                              font=("DejaVu Sans", 34, "bold"))
        self.value.pack(side="left", anchor="s")
        tk.Label(row, text=unit, bg=PANEL, fg=MUTED,
                 font=("DejaVu Sans", 13)).pack(side="left", anchor="s", padx=(8, 4), pady=7)

    def set(self, value: str) -> None:
        self.value.configure(text=value)


class TimeSeriesChart(tk.Frame):
    """Small dependency-free rolling line chart for the kiosk display."""

    def __init__(self, parent: tk.Widget, title: str, unit: str, color: str,
                 minimum: float, maximum: float):
        super().__init__(parent, bg=PANEL, highlightthickness=1, highlightbackground="#203a53")
        self.unit = unit
        self.color = color
        self.minimum = minimum
        self.maximum = maximum
        self.values: deque[float | None] = deque(maxlen=600)
        heading = tk.Frame(self, bg=PANEL)
        heading.pack(fill="x", padx=18, pady=(14, 2))
        tk.Label(heading, text=title.upper(), bg=PANEL, fg=MUTED,
                 font=("DejaVu Sans", 10, "bold")).pack(side="left")
        self.latest = tk.Label(heading, text="--", bg=PANEL, fg=TEXT,
                               font=("DejaVu Sans", 11, "bold"))
        self.latest.pack(side="right")
        self.canvas = tk.Canvas(self, bg=PANEL, highlightthickness=0, height=150)
        self.canvas.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.canvas.bind("<Configure>", lambda _event: self.draw())

    def add(self, value: float | None) -> None:
        self.values.append(value)
        self.latest.configure(text="--" if value is None else f"{value:.2f} {self.unit}")
        self.draw()

    def draw(self) -> None:
        canvas = self.canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 120)
        height = max(canvas.winfo_height(), 80)
        left, top, right, bottom = 42, 10, width - 10, height - 24
        for fraction in (0.0, 0.5, 1.0):
            y = bottom - fraction * (bottom - top)
            canvas.create_line(left, y, right, y, fill="#203a53", width=1)
            label = self.minimum + fraction * (self.maximum - self.minimum)
            canvas.create_text(left - 6, y, text=f"{label:g}", fill=MUTED,
                               anchor="e", font=("DejaVu Sans", 8))
        canvas.create_text(left, bottom + 12, text="60 s ago", fill=MUTED,
                           anchor="w", font=("DejaVu Sans", 8))
        canvas.create_text(right, bottom + 12, text="now", fill=MUTED,
                           anchor="e", font=("DejaVu Sans", 8))
        if len(self.values) < 2:
            return
        points: list[float] = []
        count = len(self.values)
        for index, value in enumerate(self.values):
            if value is None:
                if len(points) >= 4:
                    canvas.create_line(*points, fill=self.color, width=2, smooth=True)
                points = []
                continue
            x = left + index / max(count - 1, 1) * (right - left)
            bounded = min(self.maximum, max(self.minimum, value))
            y = bottom - (bounded - self.minimum) / (self.maximum - self.minimum) * (bottom - top)
            points.extend((x, y))
        if len(points) >= 4:
            canvas.create_line(*points, fill=self.color, width=2, smooth=True)


class WindTunnelUI(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.model = WindTunnelModel()
        self.meter = PCE423Reader()
        self.title("Wind Tunnel Control")
        self.configure(bg=BG)
        self.attributes("-fullscreen", True)
        self.bind("<F11>", self.toggle_fullscreen)
        self.bind("<Escape>", lambda _event: self.attributes("-fullscreen", False))
        self.build_ui()
        self.tick()

    def build_ui(self) -> None:
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=36, pady=(26, 18))
        title_box = tk.Frame(header, bg=BG)
        title_box.pack(side="left")
        tk.Label(title_box, text="WIND TUNNEL", bg=BG, fg=TEXT,
                 font=("DejaVu Sans", 25, "bold")).pack(anchor="w")
        tk.Label(title_box, text="CONTROL & MONITORING", bg=BG, fg=MUTED,
                 font=("DejaVu Sans", 10, "bold")).pack(anchor="w")

        self.clock = tk.Label(header, text="", bg=BG, fg=MUTED,
                              font=("DejaVu Sans Mono", 14))
        self.clock.pack(side="right")
        self.status = tk.Label(header, text="●  STANDBY", bg=PANEL_ALT, fg=AMBER,
                               font=("DejaVu Sans", 12, "bold"), padx=18, pady=10)
        self.status.pack(side="right", padx=22)

        content = tk.Frame(self, bg=BG)
        content.pack(fill="both", expand=True, padx=36, pady=(0, 30))
        content.grid_columnconfigure(0, weight=3)
        content.grid_columnconfigure(1, weight=2)
        content.grid_rowconfigure(0, weight=1)

        telemetry = tk.Frame(content, bg=BG)
        telemetry.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        for col in range(2):
            telemetry.grid_columnconfigure(col, weight=1)
        telemetry.grid_rowconfigure(0, weight=2)
        telemetry.grid_rowconfigure(1, weight=3)

        self.airspeed = MetricCard(telemetry, "Airspeed", "m/s")
        self.airspeed.grid(row=0, column=0, sticky="nsew", padx=(0, 7), pady=(0, 7))
        self.temperature = MetricCard(telemetry, "Air temperature", "°C", AMBER)
        self.temperature.grid(row=0, column=1, sticky="nsew", padx=(7, 0), pady=(0, 7))
        self.airspeed_chart = TimeSeriesChart(telemetry, "Airspeed — last 60 seconds",
                                              "m/s", CYAN, 0, 40)
        self.airspeed_chart.grid(row=1, column=0, sticky="nsew", padx=(0, 7), pady=(7, 0))
        self.temperature_chart = TimeSeriesChart(telemetry, "Temperature — last 60 seconds",
                                                 "°C", AMBER, 0, 50)
        self.temperature_chart.grid(row=1, column=1, sticky="nsew", padx=(7, 0), pady=(7, 0))

        controls = tk.Frame(content, bg=PANEL, highlightthickness=1, highlightbackground="#203a53")
        controls.grid(row=0, column=1, sticky="nsew", padx=(14, 0))
        tk.Label(controls, text="RUN CONTROL", bg=PANEL, fg=TEXT,
                 font=("DejaVu Sans", 16, "bold")).pack(anchor="w", padx=26, pady=(24, 6))
        tk.Label(controls, text="Target airspeed", bg=PANEL, fg=MUTED,
                 font=("DejaVu Sans", 11)).pack(anchor="w", padx=26, pady=(18, 0))
        self.target_label = tk.Label(controls, text="20.0 m/s", bg=PANEL, fg=CYAN,
                                     font=("DejaVu Sans", 30, "bold"))
        self.target_label.pack(anchor="w", padx=26, pady=(2, 8))
        self.target = tk.Scale(controls, from_=0, to=40, resolution=0.5,
                               orient="horizontal", showvalue=False, bg=PANEL,
                               fg=TEXT, troughcolor="#29445e", activebackground=CYAN,
                               highlightthickness=0, command=self.set_target)
        self.target.set(20)
        self.target.pack(fill="x", padx=22, pady=(0, 24))

        self.start_button = tk.Button(controls, text="START RUN", command=self.start,
                                      bg=GREEN, fg="#052014", activebackground="#6ee7b7",
                                      relief="flat", font=("DejaVu Sans", 15, "bold"), pady=15)
        self.start_button.pack(fill="x", padx=26, pady=(8, 10))
        self.stop_button = tk.Button(controls, text="STOP", command=self.stop,
                                     bg=RED, fg="white", activebackground="#ff7a84",
                                     relief="flat", font=("DejaVu Sans", 15, "bold"), pady=15)
        self.stop_button.pack(fill="x", padx=26, pady=(0, 18))
        self.meter_link = tk.Label(controls, text="PCE-423  •  WAITING", bg=PANEL,
                                   fg=AMBER, font=("DejaVu Sans", 10, "bold"))
        self.meter_link.pack(anchor="w", padx=26, pady=(2, 0))
        tk.Label(controls, text="SIMULATION MODE\nNo hardware output is active",
                 bg="#3b2f13", fg=AMBER, justify="left",
                 font=("DejaVu Sans", 10, "bold"), padx=14, pady=10).pack(
                     fill="x", side="bottom", padx=26, pady=24)

    def set_target(self, value: str) -> None:
        self.model.target_speed = float(value)
        self.target_label.configure(text=f"{float(value):.1f} m/s")

    def start(self) -> None:
        self.model.running = True
        self.status.configure(text="●  RUNNING", fg=GREEN)

    def stop(self) -> None:
        self.model.running = False
        self.status.configure(text="●  STOPPING", fg=RED)

    def toggle_fullscreen(self, _event: tk.Event) -> None:
        self.attributes("-fullscreen", not self.attributes("-fullscreen"))

    def tick(self) -> None:
        self.model.update()
        airspeed, temperature, updated, error = self.meter.snapshot()
        meter_live = updated > 0 and time.monotonic() - updated < 3.0
        if meter_live:
            self.model.airspeed = airspeed or 0.0
            self.model.temperature = temperature
        if not self.model.running and self.model.airspeed == 0:
            self.status.configure(text="●  STANDBY", fg=AMBER)
        self.airspeed.set(f"{self.model.airspeed:.2f}" if meter_live else "--")
        self.temperature.set(f"{self.model.temperature:.1f}" if meter_live else "--")
        self.airspeed_chart.add(self.model.airspeed if meter_live else None)
        self.temperature_chart.add(self.model.temperature if meter_live else None)
        self.meter_link.configure(text="PCE-423  •  LIVE" if meter_live else "PCE-423  •  WAITING",
                                  fg=GREEN if meter_live else AMBER)
        self.clock.configure(text=datetime.now().strftime("%a  %b %d   %H:%M:%S"))
        self.after(100, self.tick)


if __name__ == "__main__":
    WindTunnelUI().mainloop()
