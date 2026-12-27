# AURÉLIA OS — First Light 0.1.0

A responsive, offline-capable web-app shell for the Galaxy Z Fold family. This is the first practical UI milestone in the AURÉLIA OS project.

## Run it

Serve this directory from a static HTTPS host (GitHub Pages works) or a local development server. Opening `index.html` directly with `file://` displays the interface, but service-worker offline caching and PWA installation require a secure origin (HTTPS or localhost).

## Install on a Galaxy Z Fold5

1. Publish the `aurelia/` directory on GitHub Pages or another HTTPS static host.
2. Open the published `aurelia/index.html` in Samsung Internet or Chrome.
3. Open the browser menu and choose **Add page to** / **Install app** / **Add to Home screen** (wording varies by browser).
4. Launch AURÉLIA from the home screen. The service worker caches the app shell after the first successful visit.

## Included

- Fold-friendly responsive layout for cover and inner displays.
- Local clock and best-effort battery API detection (browser support varies).
- Sisters' Palace and project source shortcuts.
- Local-only quick preferences.
- Offline cache for the app shell.
- Accessible dialogs and reduced-motion support.
- Seven-tap developer diagnostics Easter egg.

## Honest boundaries

This is a web app/PWA shell, **not** a native Android APK, custom ROM, firmware, or replacement Android launcher. It does not request root, device-admin, accessibility, microphone, camera, contacts, or file permissions. It cannot read full system telemetry; battery information is shown only if the browser exposes the Battery Status API. The Gallery tile is a clearly marked placeholder for the next milestone.

## Next milestones

1. Gallery: local image import and responsive artwork grid.
2. Native Android wrapper: Kotlin/Gradle project with a WebView shell, scoped storage, and a share/import flow.
3. Fold-aware polish: cover-screen and inner-screen layout testing on the actual SM-F946U.
4. Automated checks: HTML/JS validation, manifest validation, and offline smoke tests.

## Repository

The source lives in [xskyosx/luna-os](https://github.com/xskyosx/luna-os/tree/aurelia-fold5-first-light/aurelia) on branch `aurelia-fold5-first-light`.
