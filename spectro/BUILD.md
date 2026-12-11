# Building spectro

## Executable (PyInstaller)

    python3 -m venv .venv && source .venv/bin/activate
    pip install numpy pyqtgraph PyQt5 pyinstaller
    pyinstaller --onefile --name spectro --collect-all pyqtgraph spectro.py
    ./dist/spectro

## AppImage

    mkdir -p Spectro.AppDir/usr/bin
    cp dist/spectro Spectro.AppDir/usr/bin/

Create `Spectro.AppDir/AppRun`:

    #!/bin/sh
    HERE="$(dirname "$(readlink -f "$0")")"
    exec "$HERE/usr/bin/spectro" "$@"

Create `Spectro.AppDir/spectro.desktop`:

    [Desktop Entry]
    Type=Application
    Name=Spectro
    Exec=spectro
    Icon=spectro
    Categories=AudioVideo;Audio;

Add a 256x256 PNG icon as `Spectro.AppDir/spectro.png`, then:

    chmod +x Spectro.AppDir/AppRun
    wget https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage
    chmod +x appimagetool-x86_64.AppImage
    ARCH=x86_64 ./appimagetool-x86_64.AppImage Spectro.AppDir Spectro-x86_64.AppImage

Run with `./Spectro-x86_64.AppImage`.

## Notes

- The app calls `parec`, which the bundle excludes. Install `pulseaudio-utils` on the target machine.
- Build on an older distro (Ubuntu 20.04 or 22.04) for glibc compatibility.
- If Qt fails with an `xcb` plugin error, run `sudo apt install libxcb-cursor0`.
- Publish the `.AppImage` through GitHub Releases, not the repository.
