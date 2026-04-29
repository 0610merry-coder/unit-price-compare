# Handoff

最終更新: 2026-04-23

## 現在の状態

- Flutter の幼児向け電車アプリ本体は起動可能な状態。
- 画面は Home / Train Select / Drive / Real Drive。
- 電車選択画面から `かんたんモード` と `リアルモード` を選べる。
- 表示名は `はやぶさ` ではなく `ハヤブサ`、`いこま` ではなく `こまち`。
- リアルモードの運転表示は `力行` から、子どもにもわかる `加速` に変更済み。
- 出発音声は `しゅっぱつ！しんこう！`。
- 走行中の効果音として、言葉ではない `ガタンゴトン` 風ループ音を追加済み。
- リアルモードの町並みに、住宅地・田んぼ・川沿い・市街地の変化を追加済み。
- リアルモードに、走行中に奥から手前へ近づく踏切演出を追加済み。
- 駅到着前は、左右ホーム・屋根・柱・照明・ベンチを描いて駅構内に入る感じを強化済み。

## 主な実装

- 6種類の電車ペインターをアプリ画面に反映済み。
- `TrainView` が選択画面と走行画面の共通電車表示を担当。
- `RealisticSceneryView` がリアルモードの縦型進行方向ビューを担当。
- `RealisticSceneryView` は景色区間、踏切、駅構内進入演出も担当。
- `departure_voice` 系サービスで出発音声を再生。
- `running_sound` 系サービスで走行効果音を再生。
- Web は Dart 側で短い WAV を生成してループ再生。
- Android は `MainActivity.kt` の `AudioTrack` で簡易的に走行音を合成。

## 重要ファイル

- `lib/screens/drive_screen.dart`
- `lib/screens/real_drive_screen.dart`
- `lib/screens/train_select_screen.dart`
- `lib/widgets/train_view.dart`
- `lib/widgets/realistic_scenery_view.dart`
- `lib/train_painters_preview.dart`
- `lib/services/departure_voice.dart`
- `lib/services/running_sound.dart`
- `android/app/src/main/kotlin/com/example/toddler_train_app/MainActivity.kt`

## 確認結果

- `flutter analyze`: `No issues found!`
- `flutter build web`: 成功
- `flutter build apk --debug`: 未完了

Android APK ビルドは、コードエラーではなく、親フォルダ名 `AI作業用フォルダ` が Gradle 実行時に文字化けし、Flutter SDK の Gradle パスを見失って停止した。

## スマホのブラウザで確認するコマンド

```powershell
cd "C:\Users\user\Desktop\AI作業用フォルダ\toddler_train_app"
flutter run -d web-server --web-hostname 0.0.0.0 --web-port 8080 -t lib/main.dart
```

スマホで開くURLは、PCのWi-Fi IPv4に合わせる。

例:

```text
http://192.168.11.9:8080
```

IPが変わった場合は、PCで `ipconfig` を実行して `Wi-Fi` の IPv4 アドレスを確認する。

## 次にやるとよいこと

1. スマホのブラウザで、かんたんモードとリアルモードの全体操作を確認。
2. `すすむ` / `加速 +` で `しゅっぱつ！しんこう！` と走行音が鳴るか確認。
3. Android実機アプリとしてAPK確認したい場合は、プロジェクトを英数字だけのパスに移してから `flutter build apk --debug` を再実行。
