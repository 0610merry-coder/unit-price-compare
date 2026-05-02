# Free Materials Import Notes

このフォルダは、Unity電車シミュレーターの見た目改善用に、無料のSkybox/HDRIとPBRテクスチャを整理して入れる場所です。

## 方針

- まずは外部3Dモデルではなく、Skybox/HDRIと軽量なテクスチャを優先する。
- スマホ向けを想定し、基本は1Kテクスチャを使う。遠景や空だけ必要に応じて2Kまでにする。
- 実在鉄道会社のロゴ、実在駅名、商標、広告素材は入れない。
- 既存の加速、ブレーキ、走行処理には触れない。

## 推奨ソース

- Poly Haven: CC0素材中心。HDRI、金属、コンクリート、砂利系の候補に使う。
- ambientCG: CC0素材中心。PBRテクスチャの金属、コンクリート、砂利、ガラス系の候補に使う。
- Unity Asset Store: 無料アセットでも各パッケージのライセンスと利用条件を個別に確認する。

## 最初に確認する候補URL

- Poly Haven License: https://polyhaven.com/license
- Poly Haven HDRIs: https://polyhaven.com/hdris
- Poly Haven Textures: https://polyhaven.com/textures
- ambientCG License: https://docs.ambientcg.com/license/
- ambientCG Gravel 010: https://ambientcg.com/a/Gravel010
- ambientCG Concrete 031: https://ambientcg.com/view?id=Concrete031
- ambientCG Metal 028: https://ambientcg.com/view?id=Metal028
- ambientCG Facade 009: https://ambientcg.com/view?id=Facade009

## 商用利用時の注意

無料素材でも、配布元やアセットごとにライセンスが変わる可能性があります。
商用利用前には、必ずリリース時点の公式ライセンスページ、各素材ページ、同梱LICENSEファイルを再確認してください。
確認したライセンスページのURL、確認日、素材名をこのフォルダ内にメモとして残すことを推奨します。

## インポート時の軽量化目安

- Texture Max Size: 1024を基本にする。
- Normal Mapは必要なものだけ有効にする。
- Height/Displacement/AOは最初は使わなくてよい。
- 圧縮はモバイル向けに有効化する。
- 同じ質感の素材を大量に入れず、Rail、Concrete、Ballast、Glassの最小セットから始める。

## 割り当て先の目安

- Rail: Metal系
- Sleeper: Concreteまたは暗めのWood/Concrete系
- Ballast: Gravel/Rock系
- Platform: Concrete系
- SoundBarrier: ConcreteまたはPainted Metal系
- Building: Concrete系とGlass/Window系
