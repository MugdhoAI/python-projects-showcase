# Changelog

## 0.3.0 - 2026-12-24

### Added
- Saving a QR PNG creates the output folder when it does not exist yet.
- The file organizer recognizes avif, opus, m4v, zst, rs, go and sh files.

### Fixed
- WPA passwords must be printable ASCII characters.
- A recursive organize no longer sweeps files out of hidden folders such as `.git`.
- A file sitting in the wrong category folder is re-sorted on a recursive run.
- Planned destinations that differ only by case no longer collide on case-insensitive filesystems.
- PNG write failures and file move failures are clean CLI errors instead of tracebacks.

### Tests
- 44 tests passing.

## 0.2.0 - 2026-12-04

### Added
- The file organizer skips hidden files by default, with a new `--include-hidden` option to organize them too.
- A recursive organize removes folders left empty by the moves.

### Changed
- WPA passwords must be 8 to 63 characters in the WiFi payload builder.

### Fixed
- SSIDs and passwords containing control characters are rejected by the WiFi payload builder.

### Tests
- Coverage for the missing `qrcode` package error in PNG export, hidden files, and empty folder removal. 36 tests passing.
