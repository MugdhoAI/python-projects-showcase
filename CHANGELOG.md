# Changelog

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
