# Unity 電車運転シミュレーター最小プロトタイプ

このフォルダはUnity用の最小プロトタイプです。

## 一番簡単な使い方

1. Unity Hubを開く
2. `Add` または `Open` から、このフォルダを選ぶ
3. Unityで開いたら、上メニューの `Tools > Train Simulator > Create PrototypeRoot` を押す
4. 上部の `Play` を押す

## 操作

- `W` 長押し: 加速
- `S` 長押し: ブレーキ
- 右下の `Accel W`: 画面ボタンで加速
- 右下の `Brake S`: 画面ボタンでブレーキ

速度は右上に表示されます。ブレーキ中は `Brake B5`、通常時は `Brake B0` と表示されます。

## 自動生成されるもの

- 線路
- 左右の駅ホーム
- ホーム通過後のビル街
- 防音壁
- 架線柱
- 運転席視点カメラ
- 速度表示UI
- 加速/ブレーキボタン

## 使うスクリプト

- `Assets/Scripts/TrainSimulatorPrototype.cs`
- `Assets/Editor/CreateTrainSimulatorPrototypeScene.cs`

手動で設定する場合は、空のGameObject `PrototypeRoot` を作り、`TrainSimulatorPrototype.cs` をアタッチしてください。
