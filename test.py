import sys
import numpy as np
import SoapySDR
from SoapySDR import *
from PyQt6 import QtWidgets, QtCore
import pyqtgraph as pg

# --------------------
# SDR CONFIG
# --------------------
SAMPLE_RATE = 5e6
CENTER_FREQ = 100e6
GAIN = 30
FFT_SIZE = 1024
WATERFALL_LINES = 300

# --------------------
# SETUP SDR
# --------------------
results = SoapySDR.Device.enumerate()
for result in results:
    print(result)
hackrf = next(r for r in results if r["driver"] == "hackrf")
sdr = SoapySDR.Device(hackrf)

sdr.setSampleRate(SOAPY_SDR_RX, 0, SAMPLE_RATE)
sdr.setFrequency(SOAPY_SDR_RX, 0, CENTER_FREQ)
sdr.setGain(SOAPY_SDR_RX, 0, GAIN)

rxStream = sdr.setupStream(SOAPY_SDR_RX, SOAPY_SDR_CF32)
sdr.activateStream(rxStream)

rx_buffer = np.zeros(FFT_SIZE, np.complex64)

# --------------------
# QT APP
# --------------------
app = QtWidgets.QApplication(sys.argv)
win = pg.GraphicsLayoutWidget(title="HackRF Waterfall")
win.resize(1000, 600)
win.show()

plot = win.addPlot()
plot.setLabel("bottom", "Frequency Offset", units="MHz")
plot.setLabel("left", "Time")
plot.setTitle(f"{CENTER_FREQ/1e6:.1f} MHz")

img = pg.ImageItem()
plot.addItem(img)

plot.setLimits(xMin=-SAMPLE_RATE/2e6, xMax=SAMPLE_RATE/2e6)

# Colormap
cmap = pg.colormap.get("inferno")
img.setLookupTable(cmap.getLookupTable())

# Waterfall buffer
waterfall = np.zeros((WATERFALL_LINES, FFT_SIZE), dtype=np.float32)

# Scale image
img.scale((SAMPLE_RATE / 1e6) / FFT_SIZE, 1)

# --------------------
# UPDATE LOOP
# --------------------
def update():
    sr = sdr.readStream(rxStream, [rx_buffer], FFT_SIZE)
    if sr.ret != FFT_SIZE:
        return

    fft = np.fft.fftshift(np.fft.fft(rx_buffer))
    power = 20 * np.log10(np.abs(fft) + 1e-12)

    waterfall[:-1] = waterfall[1:]
    waterfall[-1] = power

    img.setImage(waterfall, autoLevels=False)

timer = QtCore.QTimer()
timer.timeout.connect(update)
timer.start(10)  # ~100 FPS target

# --------------------
# CLEAN EXIT
# --------------------
def cleanup():
    sdr.deactivateStream(rxStream)
    sdr.closeStream(rxStream)

app.aboutToQuit.connect(cleanup)
sys.exit(app.exec())

