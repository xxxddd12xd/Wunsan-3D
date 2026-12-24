# 文山高中正門 3D

![預覽](blender/preview.png)

雙擊 `start.bat` 會開啟瀏覽器（需要 Node.js）。不能直接雙擊 index.html，瀏覽器會擋本機模型檔。

## 操作

- 上方按鈕切換 13 個視角，可直接點擊伸縮門、柵欄機、側門。
- 「畫質」切換高／中／低；手機預設低。掉幀時會自動降低解析度。
- 「統計」顯示幀率、三角面、draw calls；「LOD 上色」以紅／黃／藍標示 L0／L1／L2，灰色是沒有分級的物件。
- 網址參數：`?view=0~12&time=5~21&q=high|mid|low`，另有 `stats`、`lod`（開啟上述顯示）、`fixed`（關閉自動解析度）、`webgl`（強制用 WebGL2）。

## 檔案

| 位置 | 內容 |
|---|---|
| `blender/0_fetch_assets.py` | 下載 Poly Haven CC0 掃描素材到 `blender/assets/`（約 280 MB，不在 git 內） |
| `blender/1_make_textures.py` | 產生 PBR 貼圖、葉片與貼花圖集、招牌、字形（需 Pillow、numpy，約 2 分鐘） |
| `blender/2_build_scene.py` | 建模，輸出 `wunsan_gate.blend`、`build/*.glb`、`scene.json` |
| `blender/lib_mesh.py`、`lib_plants.py` | 建模工具（LOD、倒角、琉璃瓦）與植栽 |
| `blender/3_make_sky.py` | HDRI 轉成網頁用天空 |
| `web/tools/assets.mjs` | 貼圖轉 KTX2、模型以 Meshopt 壓縮 |
| `web/tools/bake.html` | 烘焙天空可見度（大範圍環境遮蔽） |
| `web/src/` | `main.js` 主程式、`lod.js` LOD、`materials.js` 材質、`light.js` 光照與陰影 |
| `web/dist/` | 建置結果，整個上傳到靜態網站空間即可（單檔都小於 25 MB） |

## 修改後重新產生

只看網頁或改 `web/src/` 不需要這些步驟。`blender/` 的 `assets/`、`textures/`、`build/` 與 `.blend` 不在 git 內，剛 clone 下來要先執行前兩行：

```
cd blender
python 0_fetch_assets.py      # 首次：下載素材
python 1_make_textures.py     # 首次：產生貼圖
blender -b --factory-startup -P 2_build_scene.py
cd ../web
npm run assets     # 壓縮模型與有變動的貼圖
npm run bake       # 會開啟烘焙頁，看到「完成」後關閉（建築或樹木移動過才需要）
npm run build
```

## 注意

- `2_build_scene.py` 會覆寫 .blend 與 .glb。要在 Blender 手動修改請另存新檔。
- 請保留物件名稱 `SG_*`、`Boom_Arm`、`BarrierBox`、`GateLeaf`、`名稱__L0/L1/L2`，以及材質名稱；網頁靠名稱對應 LOD、動畫與材質。
- 植物的頂點色是資料（R 遮蔽、G 擺動、B 相位），不是顏色。
- 太陽軌跡為了讓正面受光而調整過；實際校門朝北，多數時間是背光。
- 素材授權：Poly Haven，CC0。
