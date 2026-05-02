# Unityでの無料素材セットアップ手順

## まず押す場所

Unity上部メニューから次を選んでください。

`Tools > Train Simulator > Setup Free Materials`

これで以下が自動で行われます。

- `Assets/ExternalAssets/FreeMaterials` のフォルダ作成
- 基本Materialの作成
- `PrototypeRoot` の `External Material Overrides` への割り当て

## 素材を入れる場所

- Skybox/HDRI: `Assets/ExternalAssets/FreeMaterials/HDRI_Skybox`
- 金属: `Assets/ExternalAssets/FreeMaterials/Textures/Metal`
- コンクリート: `Assets/ExternalAssets/FreeMaterials/Textures/Concrete`
- 砂利/バラスト: `Assets/ExternalAssets/FreeMaterials/Textures/Ballast_Gravel`
- ガラス/窓: `Assets/ExternalAssets/FreeMaterials/Textures/Glass_Window`

## Materialを編集する場所

- レール: `Assets/ExternalAssets/FreeMaterials/Materials/Rail`
- 枕木: `Assets/ExternalAssets/FreeMaterials/Materials/Sleeper`
- バラスト: `Assets/ExternalAssets/FreeMaterials/Materials/Ballast`
- ホーム: `Assets/ExternalAssets/FreeMaterials/Materials/Platform`
- 防音壁: `Assets/ExternalAssets/FreeMaterials/Materials/SoundBarrier`
- ビル: `Assets/ExternalAssets/FreeMaterials/Materials/Building`

## 注意

Play中に生成された線路やビルへ直接Materialをドラッグしても保存されません。
Materialは `PrototypeRoot` の `External Material Overrides`、または上記のMaterialファイル側で編集してください。
