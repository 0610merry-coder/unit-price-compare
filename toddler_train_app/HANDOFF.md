# Handoff

最終更新: 2026-04-23

## 現在の状態

- Flutter の幼児向け電車アプリ本体はビルド可能な状態
- `flutter analyze` は通過済み
- 電車選択画面と走行画面は、最新のカスタムペインター見た目に反映済み
- 出発音声の文言は `しゅっぱつ！しんこう！` に変更済み
- 表示名は `ハヤブサ`、`こまち` に変更済み

## 完了済み

- 3画面構成のアプリ実装
  - Home
  - Train Select
  - Drive
- `TrainView` による選択画面・走行画面の共通描画
- 背景、駅、線路、スクロール表現の実装
- 走行制御
  - `すすむ`
  - `とまる`
  - `ならす`
- 星報酬ロジック
  - 駅チャンス中に止まると `★ +1`
- 電車ペインターの追加と調整
  - Hayabusa
  - Laview
  - Hinotori
  - Komachi
  - Doctor Yellow
  - Tobu Tojo Line
- ペインター比較用プレビュー画面
  - `lib/train_painters_preview.dart`
- 単体デモ
  - `lib/hayabusa_painter_demo.dart`
  - `lib/laview_painter_demo.dart`
  - `lib/doctor_yellow_painter_demo.dart`
  - `lib/tobu_tojo_painter_demo.dart`
- 音声
  - Web TTS 文言更新済み
  - Android ネイティブ TTS 文言更新済み

## 主な編集ファイル

- `lib/main.dart`
- `lib/models/train_type.dart`
- `lib/screens/home_screen.dart`
- `lib/screens/train_select_screen.dart`
- `lib/screens/drive_screen.dart`
- `lib/widgets/train_view.dart`
- `lib/widgets/control_button.dart`
- `lib/services/departure_voice.dart`
- `lib/services/departure_voice_web.dart`
- `lib/services/departure_voice_io.dart`
- `lib/services/departure_voice_stub.dart`
- `lib/train_painters_preview.dart`
- `lib/hayabusa_painter_demo.dart`
- `lib/laview_painter_demo.dart`
- `lib/hinotori_painter_demo.dart`
- `lib/doctor_yellow_painter_demo.dart`
- `lib/tobu_tojo_painter_demo.dart`
- `android/app/src/main/kotlin/com/example/toddler_train_app/MainActivity.kt`

## 未完了 / 次回やること

- Android 実機での最終確認
  - 現時点では `flutter devices` にスマホが出ていない
  - まずは同一 Wi-Fi のブラウザ確認で代替していた
- Android 実機で音声確認
  - Kotlin 側の文言は更新済みだが、実機での最終再生確認は未実施
- 電車見た目の最終微調整
  - ユーザーの好みに合わせて更に詰める余地あり
  - 特にラビュー、ハヤブサ、こまちは継続調整の可能性あり
- enum 名の整理
  - `TrainType.ikoma` は内部名のまま
  - 表示上は `こまち`、描画も `KomachiPainter`
  - 内部名も `komachi` に直したい場合は追加リファクタが必要

## 既知の注意点

- `lib/train_painters_preview.dart` が現在のペインターの実質的な元ファイル
  - アプリ本体の `TrainView` はこのファイルのペインターを import して使っている
- スマホのブラウザ確認では `web-server` を使用
  - Web では `hot reload` が不安定なことがある
  - 反映には `R`、またはブラウザ再読み込みが安全
- 親ディレクトリ側の Git ワークツリーには、このアプリ以外の大量の変更が見えている
  - Git 操作は `toddler_train_app` 配下のファイルに限定して慎重に行うこと

## 実行コマンド

### PC ブラウザ確認

```powershell
cd "C:\Users\user\Desktop\AI作業用フォルダ\toddler_train_app"
flutter run -d chrome -t lib/main.dart
```

### スマホのブラウザ確認

```powershell
cd "C:\Users\user\Desktop\AI作業用フォルダ\toddler_train_app"
flutter run -d web-server --web-hostname 0.0.0.0 --web-port 8080 -t lib/main.dart
```

スマホで開く URL:

```text
http://192.168.11.9:8080
```

注意:

- この IP は変わる可能性がある
- 次回は `ipconfig` の `Wi-Fi 2` の IPv4 を確認してから案内する

### プレビュー画面

```powershell
flutter run -d chrome -t lib/train_painters_preview.dart
```

## 直近の検証結果

- `flutter analyze`
  - `No issues found!`

## 次回のおすすめ着手順

1. `flutter devices` で Android 実機が見えるか確認
2. 見えない場合は Web で `lib/main.dart` をスマホ確認
3. `すすむ` ボタンで音声が期待どおりか確認
4. 必要なら電車の形だけピンポイントで再調整
