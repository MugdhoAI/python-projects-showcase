# Python Utility Projects Showcase

This repository contains two working Python utility projects, plus documentation and a video demo for them.

## Project Demo and Overview

### Full Documentation

[Download or view the project PDF guide](./The_Python_Engineering_Schematic.pdf)

Video demo: [The Design Patterns of Pro Python Projects](./The_Design_Patterns_of_Pro_Python_Projects.mp4)

## Projects

### 1. WiFi QR Code Generator

`wifi_qr_generator.py` builds a scannable WiFi QR payload in the ZXing `WIFI:` format, with correct escaping of special characters in the network name and password, validation of the security type and password rules, and an optional PNG export. SSIDs are limited to 32 octets, WPA passwords must be 8 to 63 printable ASCII characters, and SSIDs and passwords must not contain control characters. WEP keys must be 5 or 13 ASCII characters, or 10 or 26 hex digits.

```bash
python wifi_qr_generator.py HomeNet secret123
# WIFI:T:WPA;S:HomeNet;P:secret123;H:false;;

python wifi_qr_generator.py HomeNet secret123 --output wifi.png   # needs: pip install qrcode
python wifi_qr_generator.py Cafe --security nopass
```

### 2. File Organizer

`file_organizer.py` cleans up a cluttered directory by sorting its files into category folders (Images, Documents, Audio, Video, Archives, Code, Other). It never overwrites an existing file, leaves subdirectories alone, and supports a dry run preview. With `--recursive` it organizes files in subfolders too, moving them up into the top level category folders while leaving files that are already organized where they are, and it removes folders left empty by the moves. Hidden files and hidden folders (names starting with a dot, such as `.git`) are left alone unless `--include-hidden` is passed, and a file sitting in the wrong category folder is re-sorted on a recursive run. After a run it prints a per-category summary.

```bash
python file_organizer.py ~/Downloads --dry-run   # preview the moves
python file_organizer.py ~/Downloads             # do the sorting
python file_organizer.py ~/Downloads --recursive # include subfolders
python file_organizer.py ~/Downloads --include-hidden # also organize hidden files
```

## Tests

Both projects are covered by 44 pytest tests in `tests/`:

```bash
pip install pytest
python -m pytest tests/ -q
```

See [CHANGELOG.md](./CHANGELOG.md) for what changed in each version.
