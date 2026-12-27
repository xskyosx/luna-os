# AURÉLIA OS — Native Android shell

This is the first native Android wrapper for the First Light interface. It is a normal installable Android application that hosts the bundled AURÉLIA web UI in a WebView.

## Build

Requirements:
- Android Studio with Android SDK Platform 35
- JDK 17
- Gradle 8.9 or a compatible Gradle installation

Open the `android/` folder in Android Studio and allow Gradle sync. From a terminal with Gradle installed:

```sh
gradle :app:assembleDebug
```

The debug APK is produced at:

```
app/build/outputs/apk/debug/app-debug.apk
```

Install over USB with Android platform tools:

```sh
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

## Fold5 notes

- Package: `com.aurelia.os`
- Minimum Android: API 26
- Compile/target SDK: 35
- Java/Kotlin target: 17
- UI: responsive bundled HTML, adapting to the available WebView width
- Workspace: offline module search, live result count, and `/` keyboard shortcut to focus search
- Gallery: Android document/photo picker, previewed locally in the app session

## Privacy and permissions

The app intentionally declares no INTERNET, storage, camera, microphone, contacts, accessibility, device-admin, or root permissions. Gallery access is initiated by the user through Android's system document picker. Selected image URIs are passed to the WebView for local preview; no upload endpoint exists.

The app is not a custom ROM, firmware, or privileged system app. It cannot modify One UI or Samsung firmware.

## Use AURÉLIA as the Android home launcher

The Android activity is registered both as a normal app entry and as a HOME activity. After installing, open Android Settings → Apps → Choose default apps → Home app (wording varies by One UI version), then select **AURÉLIA OS**. You can still open AURÉLIA from the app drawer. To switch back, choose One UI Home in the same setting.

## Current scope

The Gallery is a local, temporary preview. It does not yet create a persistent managed album. The app has not been device-tested on the SM-F946U yet; test on an emulator and then the Fold5 before relying on it.
