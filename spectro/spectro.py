#!/usr/bin/env python3
"""Live spectrum analyser + spectrogram for whatever your Linux laptop plays.

Captures the default output's monitor source through parec (PulseAudio or PipeWire).
Usage: python3 spectro.py [monitor_source_name]
List sources: pactl list short sources
"""
import subprocess
import sys
import threading

import numpy as np
import pyqtgraph as pg
from pyqtgraph.Qt import QtCore, QtWidgets

RATE = 44100
N = 4096            # FFT size
HOP = 512           # samples read per chunk
HISTORY = 400       # spectrogram rows
BANDS = 500         # log-spaced frequency points
FMIN, FMAX = 20, 20000
DB_MIN, DB_MAX = -90, 0
FPS = 40

device = sys.argv[1] if len(sys.argv) > 1 else "@DEFAULT_MONITOR@"

buf = np.zeros(N, dtype=np.float32)
lock = threading.Lock()


def capture():
    global buf
    cmd = ["parec", f"--device={device}", "--format=float32le",
           f"--rate={RATE}", "--channels=1", "--latency-msec=20"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    chunk = HOP * 4
    while True:
        data = proc.stdout.read(chunk)
        if not data:
            break
        x = np.frombuffer(data, dtype=np.float32)
        with lock:
            buf = np.concatenate((buf[len(x):], x))


threading.Thread(target=capture, daemon=True).start()

window = np.hanning(N).astype(np.float32)
freqs = np.fft.rfftfreq(N, 1 / RATE)
bands = np.geomspace(FMIN, FMAX, BANDS)
xlog = np.log10(bands)
ticks = [(np.log10(f), (f"{f/1000:g}k" if f >= 1000 else f"{f:g}"))
         for f in (20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000)]

app = pg.mkQApp("Spectro")
win = pg.GraphicsLayoutWidget(title="Spectrum Analyser")
win.resize(1100, 750)
pg.setConfigOptions(antialias=True)

p1 = win.addPlot(row=0, col=0)
p1.setLabel("left", "dB")
p1.setYRange(DB_MIN, DB_MAX)
p1.setXRange(xlog[0], xlog[-1], padding=0)
p1.getAxis("bottom").setTicks([ticks])
p1.showGrid(x=True, y=True, alpha=0.3)
curve = p1.plot(xlog, np.full(BANDS, DB_MIN), pen=pg.mkPen("c", width=2),
                fillLevel=DB_MIN, brush=(0, 200, 255, 60))
peak = p1.plot(xlog, np.full(BANDS, DB_MIN), pen=pg.mkPen("y", width=1))
label = pg.TextItem(color="w", anchor=(1, 0))
p1.addItem(label)

p2 = win.addPlot(row=1, col=0)
p2.setLabel("left", "time")
p2.setXLink(p1)
p2.getAxis("bottom").setTicks([ticks])
p2.getAxis("left").setStyle(showValues=False)
p2.setYRange(0, HISTORY, padding=0)
img = pg.ImageItem()
p2.addItem(img)
img.setLookupTable(pg.colormap.get("inferno").getLookupTable(nPts=256))
img.setLevels((DB_MIN, DB_MAX))
img.setRect(QtCore.QRectF(xlog[0], 0, xlog[-1] - xlog[0], HISTORY))
win.ci.layout.setRowStretchFactor(0, 1)
win.ci.layout.setRowStretchFactor(1, 2)

spec_img = np.full((BANDS, HISTORY), DB_MIN, dtype=np.float32)  # [freq, time]
peak_db = np.full(BANDS, DB_MIN, dtype=np.float32)


def update():
    global spec_img, peak_db
    with lock:
        x = buf.copy()
    mag = np.abs(np.fft.rfft(x * window)) / (N / 4)
    db = 20 * np.log10(mag + 1e-10)
    db = np.interp(bands, freqs, db).astype(np.float32)
    db = np.clip(db, DB_MIN, DB_MAX)

    peak_db = np.maximum(db, peak_db - 0.6)
    curve.setData(xlog, db)
    peak.setData(xlog, peak_db)
    label.setText(f"peak {bands[np.argmax(db)]:.0f} Hz")
    label.setPos(xlog[-1], DB_MAX)

    spec_img = np.roll(spec_img, -1, axis=1)
    spec_img[:, -1] = db
    img.setImage(spec_img, autoLevels=False)


timer = QtCore.QTimer()
timer.timeout.connect(update)
timer.start(int(1000 / FPS))

win.show()
sys.exit(app.exec_() if hasattr(app, "exec_") else app.exec())
