# spectro

Live spectrum analyser and spectrogram for system audio on Linux (PulseAudio/PipeWire).

## Setup
    sudo apt install pulseaudio-utils
    pip install -r requirements.txt

## Run
    python3 spectro.py [monitor_source_name]

List sources with `pactl list short sources`.

## Build
See [BUILD.md](BUILD.md) for executable and AppImage instructions.
