<div align="center">

# SpEcTrO

**Real-time spectrum analyser and spectrogram for whatever your Linux machine is playing.**

Play a song, a video, or a game. Spectro captures the system output and draws its frequency content live.

![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![Platform](https://img.shields.io/badge/platform-Linux-lightgrey)
![Audio](https://img.shields.io/badge/audio-PulseAudio%20%7C%20PipeWire-orange)
![License](https://img.shields.io/badge/license-MIT-green)

<!-- Add a screenshot or GIF: docs/demo.gif, then uncomment the line below -->
<!-- ![Spectro demo](docs/demo.gif) -->

</div>

---

## Features

- **Captures system audio.** Reads the monitor of your default output, so any application's sound is analysed. No microphone and no loopback cable.
- **Live spectrum.** Log-frequency magnitude plot from 20 Hz to 20 kHz with a decaying peak-hold trace and a dominant-frequency readout.
- **Scrolling spectrogram.** Waterfall view on the same frequency axis, coloured with the inferno map, so a peak in the spectrum lines up with its trail below.
- **Smooth at 40 FPS.** NumPy FFTs and PyQtGraph rendering keep the display responsive on a laptop.
- **Works on PulseAudio and PipeWire.** Capture goes through `parec`, which both provide.
- **One file.** `spectro.py` is about 120 lines and easy to read, modify, and extend.

## Quick start

```bash
# 1. System dependency (provides parec)
sudo apt install pulseaudio-utils

# 2. Python dependencies
git clone https://github.com/deepakmeno51/spectro.git
cd spectro
pip install -r requirements.txt

# 3. Play some audio, then run
python3 spectro.py
```

On Fedora use `sudo dnf install pulseaudio-utils`. On Arch use `sudo pacman -S libpulse`.

## Usage

```bash
python3 spectro.py                      # analyse the default output
python3 spectro.py <source_name>        # analyse a specific source
```

List the available sources:

```bash
pactl list short sources
```

Entries ending in `.monitor` are the outputs you can analyse. Pass one as the argument. A microphone name works too, which turns spectro into a live mic analyser.

## How it works

```
 system audio ──► parec (mono, float32, 44.1 kHz) ──► ring buffer (4096 samples)
                                                            │
                          Hann window ► rFFT ► magnitude ► dB (full-scale referenced)
                                                            │
                         resample to 500 log-spaced bands, 20 Hz to 20 kHz
                                                  ┌─────────┴─────────┐
                                           spectrum + peak hold   spectrogram
```

| Stage | Detail |
|-------|--------|
| Capture | `parec --device=@DEFAULT_MONITOR@` streams 32-bit float mono samples in a background thread |
| Window | 4096-sample Hann window, about 93 ms of audio per frame |
| Resolution | 44100 / 4096 ≈ 10.8 Hz per FFT bin |
| Scaling | Magnitude divided by N/4, so a full-scale sine reads 0 dB |
| Range | -90 dB to 0 dB |
| Frequency axis | 500 log-spaced points, 20 Hz to 20 kHz, interpolated from the linear FFT bins |
| Spectrogram | 400 rows of history, shifted one row per frame |
| Peak hold | Decays 0.6 dB per frame |

## Configuration

Edit the constants at the top of `spectro.py`:

| Constant | Default | Effect |
|----------|---------|--------|
| `RATE` | `44100` | Capture sample rate |
| `N` | `4096` | FFT size. Larger gives finer frequency resolution and slower response |
| `HOP` | `512` | Samples read per chunk |
| `HISTORY` | `400` | Spectrogram rows (time depth) |
| `BANDS` | `500` | Points on the log-frequency axis |
| `FMIN`, `FMAX` | `20`, `20000` | Displayed frequency range |
| `DB_MIN`, `DB_MAX` | `-90`, `0` | Level range and colour scale |
| `FPS` | `40` | Display refresh rate |

Low-frequency resolution is the main tradeoff. At `N = 4096`, bass notes below about 80 Hz land on a handful of bins. Raise `N` to 8192 for cleaner bass at the cost of slower response.

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| Display stays flat | Confirm audio is playing, then run `pactl list short sources` and pass a `.monitor` source explicitly |
| `parec: command not found` | Install `pulseaudio-utils` (or `libpulse` on Arch) |
| Qt error about the `xcb` plugin | `sudo apt install libxcb-cursor0` |
| Nothing but silence on PipeWire | Install `pipewire-pulse` so the PulseAudio interface exists |
| Wrong application captured | Select the right output device in your sound settings, since the monitor follows the default output |

## Build an executable or AppImage

See [BUILD.md](BUILD.md).

## Roadmap

- [ ] Pause, freeze, and screenshot controls
- [ ] Stereo view (left, right, and difference)
- [ ] Adjustable FFT size and colour map from the UI
- [ ] Mel-scale and chroma views
- [ ] Offline file analysis (WAV, FLAC, MP3)
- [ ] Per-stem pair view with overlap scoring for masking research

## Contributing

Issues and pull requests are welcome. For a larger change, open an issue first to discuss it.

## License

MIT. See [LICENSE](LICENSE).
