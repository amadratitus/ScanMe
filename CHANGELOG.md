# Changelog

## 1.6.0

- Immediate guided input validation, recommended settings, cancellation and concise errors.
- Multi-resolution decoding retries and preset decoding regression tests.

- Guided interactive CLI for all payloads, batch and decoding.
- Classic, modern and dots presets; explicit style overrides retained.
- Unified requirements including OpenCV.
- Hidden Wi-Fi password input and interactive regression tests.

## 1.5.0

- Move implementation into `src/scanme`; add main launcher and package metadata.
- Preserve legacy launcher and CLI options.
- Check decoder availability before generation; decode in grayscale.
- Reject non-text payloads and protect dangling output symlinks.
- Accept string batch paths; expand regression tests.

## 1.4.0

- CSV/JSON batch generation and per-row status reports.
- Optional offline raster QR decoding and PNG payload verification.
- Binary Git attributes and concise documentation.

## 1.3.0

- PDF cards with paper sizes, custom dimensions, titles, captions, margins, frames and alignment.
- Retained PNG/SVG exports and payload helpers.
- Added PDF tests and shortened README.

## 1.2.0

- Added Wi-Fi, vCard, email, telephone, SMS and geographic location payload helpers.
- Added payload validation, escaping, CLI options and tests.
- Existing rendering options and dependencies retained.

## 1.1.0

- Rounded and circular data modules, optional rounded finder patterns.
- Local raster logos embedded in PNG and SVG with high error correction and reserved-pattern protection.
- Added style examples and regression tests; existing CLI defaults retained.

## 1.0.0

- Offline URL and text QR generation, PNG/SVG, configurable colours, size and error correction.
- Input validation and overwrite protection.
