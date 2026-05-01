# Handoff

Last updated: 2026-05-01

## Overview

- Project: `toddler_train_app`
- Flutter/Dart train app for young children
- Main screens: Home, Train Select, Drive, Real Drive
- Keep the app simple, friendly, and touch-only.
- Real Drive is intentionally a little more simulator-like, but should not feel difficult or scary.

## Main Files

- `lib/main.dart`
- `lib/models/train_type.dart`
- `lib/screens/home_screen.dart`
- `lib/screens/train_select_screen.dart`
- `lib/screens/drive_screen.dart`
- `lib/screens/real_drive_screen.dart`
- `lib/widgets/app_design.dart`
- `lib/widgets/train_artwork.dart`
- `lib/widgets/train_view.dart`
- `lib/standalone_train_simulator_main.dart`
- `lib/services/departure_voice.dart`
- `lib/services/running_sound.dart`
- `android/app/src/main/kotlin/com/example/toddler_train_app/MainActivity.kt`

## Current Notes

- `RealDriveScreen` uses the pseudo-3D simulator UI from `standalone_train_simulator_main.dart`.
- The next-station display is shown in the electric board.
- Station distance is shorter than the first prototype so children can reach the next station sooner.
- Running sound and departure voice are still wired in.
- The app label and web metadata are set to Japanese app names.

## Build Notes

- Use Flutter from a local SDK path available on the machine.
- If Android Gradle has trouble with non-ASCII parent folder names, build from an ASCII-only copy or junction path.
- Web builds are intended for GitHub Pages.
- Android release APK is intended for personal sideloading.

## Deployment

- GitHub Actions workflow: `.github/workflows/deploy-apps.yml`
- Web output:
  - `toddler_train_app`
  - `unit_price_compare_app`
- Android APK artifact:
  - `toddler-train-app-release-apk`

## Privacy Notes

- Do not commit local machine paths, local IP addresses, API keys, tokens, or private email addresses.
- Keep generated APKs, local build output, temporary browser profiles, and audit JSON files out of Git.
