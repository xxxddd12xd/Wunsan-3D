# 文山高中正門 3D

![預覽](blender/preview.png)

雙擊 `start.bat` 會開啟瀏覽器（需要 Node.js）。不能直接雙擊 index.html，瀏覽器會擋本機模型檔。

## 操作

- 所有選項都在左下方面板；也可直接點擊伸縮門、柵欄機、側門。「回到入口」回到校門口正面。
- 「自由模式」是飛行視角：滑鼠轉向，WASD 移動，E（或空白鍵）／Q 升降，Shift 加速；按 Esc 放開滑鼠，再按一次離開。手機用搖桿移動、拖曳轉向。可飛越整個場景，範圍是 `web/src/bounds.js` 的 `FLY`。
- 可以步行的範圍是校園（含學生活動中心室內、球場與田徑場）、校門前的公園路（往東到學校後門）與停車場岔路，走到邊界會出現提示；環繞鏡頭也會留在這一帶。「跟隨公車」不受此限，關閉後會回到校門。
- 「畫質」切換高／中／低；手機預設低。掉幀時會自動降低解析度。
- 「跟隨公車」讓鏡頭跟著橘12移動，可自由旋轉縮放；公車不在場時會等下一班。
- 「統計」顯示幀率、三角面、draw calls；「LOD 上色」以紅／黃／藍標示 L0／L1／L2，灰色是沒有分級的物件。
- 「聲音」開關音效並記住設定；瀏覽器規定要先操作過頁面才能發聲，所以重新整理後點一下畫面才會響。「鐘聲」播放上課鐘，把時間停在 8～17 點整也會響。
- 網址參數（`view` 供比對參考照片）：`?view=0~28&time=5~21&q=high|mid|low`，另有 `stats`、`lod`（開啟上述顯示）、`fixed`（關閉自動解析度）、`webgl`（強制用 WebGL2）。

## 檔案

| 位置 | 內容 |
|---|---|
| `blender/0_fetch_assets.py` | 下載 Poly Haven CC0 掃描素材到 `blender/assets/`（約 280 MB，不在 git 內） |
| `blender/1_make_textures.py` | 產生 PBR 貼圖、葉片與貼花圖集、招牌、字形（需 Pillow、numpy，約 2 分鐘） |
| `blender/2_build_scene.py` | 建模，輸出 `wunsan_gate.blend`、`build/*.glb`、`scene.json` |
| `blender/6_street_textures.py` | 看板、告示、公車站與計程車招呼站的文字圖面，以及洗石子貼圖 |
| `blender/lib_street.py` | 公車站、看板圍牆、計程車招呼站、機車、停車場，以及遠處的長庚、正修外觀 |
| `blender/9_east_textures.py` | 公園路東段的草葉與紅葉貼圖（草色取自街景照片） |
| `blender/lib_east.py` | 公園路往東：宿舍立面、花台與擋土牆、學校後門、YouBike 站、木柵草坡、停車格，以及遠處大樓與長庚附屬建築 |
| `blender/8_campus_textures.py` | 校園內部的貼圖：活動中心磚面、紅陶瓦、校舍白牆、草皮、球網、布條與告示 |
| `blender/lib_campus.py` | 校園內部：學生活動中心（外觀與可走進去的室內）、球場、田徑場、教學大樓與其他校舍、校外南側遠景 |
| `blender/lib_terrain.py`、`terrain_data.json` | 地形高度場與實測高程資料（見下方「地形」） |
| `blender/fetch_terrain.py` | 重新下載並裁切高程與道路資料，平常不需要執行 |
| `blender/lib_mesh.py`、`lib_plants.py` | 建模工具（LOD、倒角、琉璃瓦）與植栽 |
| `blender/4_vehicle_textures.py` | 公車塗裝與 LED 路線牌貼圖 |
| `blender/5_build_vehicles.py`、`lib_vehicles.py` | 車輛建模，輸出 `build/vehicles.glb` 與 `vehicles.json`（尺寸、輪位、車門） |
| `blender/7_render_poster.py` | 用車輛模型渲染招呼站海報裡的計程車照片 |
| `blender/MODEL_SPEC.md`、`model_spec.json`、`check_models.py` | **模型規範**：各類物件的面數下限、材質與參考照片對照，以及自動檢查 |
| `blender/check_overlap.py` | 檢查會閃爍 (z-fighting) 的重疊面，三級 LOD 與車輛都查 |
| `blender/3_make_sky.py` | HDRI 轉成網頁用天空 |
| `web/tools/assets.mjs` | 貼圖轉 KTX2、模型以 Meshopt 壓縮 |
| `web/tools/bake.html` | 烘焙天空可見度（大範圍環境遮蔽） |
| `web/src/` | `main.js` 主程式、`lod.js` LOD、`materials.js` 材質、`light.js` 光照與陰影、`terrain.js` 地面高度、`bounds.js` 活動範圍與障礙物、`hall.js` 活動中心室內採光與地板反光 |
| `web/src/traffic/` | 號誌、路網、車輛行為（見下方「交通」） |
| `web/src/audio/` | 音效合成、混音與 3D 定位（見下方「音效」） |
| `web/tools/terrain-test.mjs`、`traffic-test.mjs`、`audio-test.mjs` | 地形、交通與音效測試（`npm test`，會先跑模型規範檢查，不需瀏覽器） |
| `web/tools/sound.html` | 音效試聽頁（`npm run sounds`） |
| `web/dist/` | 建置結果，整個上傳到靜態網站空間即可（單檔都小於 25 MB） |
| `web/wrangler.jsonc` | Cloudflare Workers 部署設定；後台連上 GitHub 後，推送到 `main` 會自動建置並部署（根目錄 `web`、建置指令 `npm run build`、單檔上限 25 MiB） |

## 修改後重新產生

只看網頁或改 `web/src/` 不需要這些步驟。`blender/` 的 `assets/`、`textures/`、`build/` 與 `.blend` 不在 git 內，剛 clone 下來要從頭依序執行：

```
cd blender
python 0_fetch_assets.py      # 首次：下載素材
python 1_make_textures.py     # 首次：產生貼圖
python 4_vehicle_textures.py  # 首次：產生公車貼圖
blender -b --factory-startup -P 5_build_vehicles.py   # 首次，或改過車輛
blender -b --factory-startup -P 7_render_poster.py    # 首次；海報用的計程車照片
python 6_street_textures.py   # 首次，或改過看板文字
python 9_east_textures.py     # 首次，或改過東段草葉
python 8_campus_textures.py   # 首次，或改過校園內部的貼圖與布條；要先跑過 1_make_textures.py
blender -b --factory-startup -P 2_build_scene.py
python check_overlap.py       # 改過模型就跑，約 6 秒；列出的位置要錯開至少 3 mm
cd ../web
npm run assets     # 壓縮模型與有變動的貼圖
npm run check      # 模型規範：面數、材質、照片顏色（npm test 也會跑）
npm run bake       # 會開啟烘焙頁，看到「完成」後關閉（建築、樹木或地形改過才需要）
npm run build
```

## 活動範圍與街道

- 範圍寫在 `web/src/bounds.js`：`ZONES` 是可步行區，`VIEW` 是環繞鏡頭範圍。
- `lib_street.py` 分兩類：`build_near()` 走得到，有三級 LOD；`build_landmarks()` 走不到（長庚、正修主樓），只有單層外觀。要開放新區域，先把該處補到能近看，再擴大 `ZONES`。
- 在 `lib_street.py` 用 `solid()` 登記的物件會寫進 `scene.json` 的 `solids`，網頁自動擋住玩家，`npm test` 也會檢查公車不會撞到。
- 看板文字改 `6_street_textures.py`。照片上看不清的字（榜單內容、計程車海報小字、部分告示）是示意；榜單學生姓名刻意遮成「王○○」。公車站牌沒有填入班次。
- 正修主樓、長庚各棟的位置與距離是依街景估計，並經過壓縮。
- 公園路東段都在 `lib_east.py`，座標 x 為負，|x| 就是離校門的里程（公尺）。學校後門以東走不到，只供遠望，樓層數依照片估計；後門公告的小字看不清，只畫出筆畫。
- 鏡頭走到東段時，全區陰影會整段移過去（`light.js` 的 `focus()`）；天空可見度的烘焙範圍沒有延伸到東段。

## 校園內部

都在 `blender/lib_campus.py`，尺寸由空拍圖換算，高度依照片中的人與籃框推估。

- 照片拍攝年代不同：球場與跑道的配色、校舍外觀照 `操場空拍1、2、3`，屋頂太陽能板照較新的衛星空拍圖。
- 活動中心室內不受日光與天空照明，由 `web/src/hall.js` 依窗戶位置計算；改動 `lib_campus.hall()` 的牆、窗或天花時，兩邊的數字要一起改。
- 高於地面又走得上去的地方（門廊、坡道、室內、舞台、教學大樓前的平台與台階）登記在 `FLOORS`，寫進 `scene.json` 的 `floors`；一步最多跨 0.45 m，舞台要走兩側台階。
- 沒有照片、依同棟其他立面推估的部分：活動中心東面與室內門口側牆、教學大樓附屬樓入口門廊的內側、最西側兩棟校舍的立面、教學大樓以南各棟的背面。
- 示意內容：看台班旗、舞台布條與門口告示的文字、賀布條上照片看不清的小字；教學大樓附屬樓的直式招牌因看不清而未做；布條人物只畫剪影。
- 天空可見度的烘焙範圍只到 y=53，球場與田徑場沒有這層環境遮蔽。

## 地形

高低起伏來自內政部 20 公尺網格 DTM（2025 年版，空載光達），以校門口路心為 0（海拔約 18.5 m）。

| 方向 | 高度 |
|---|---|
| 公園路往西（正修） | 160 m 處緩降約 1 m，過大排後回升到接近 0 |
| 公園路往東 | 60～100 m 處高約 1 m，之後降到 200 m 處的 −1.5 m；南側是高 7～11 m 的山坡 |
| 往大埤路 | 過路口後低約 0.7 m，之後幾乎平坦 |
| 校內 | 校門 +0.8 m，車道爬到 50 m 處的 +5 m，之後是平台 |

- 模型仍畫在平面設計圖上，`lib_terrain.H(x, y)` 再把每個頂點抬到地形上。`Mesh` 的 `lift` 決定方式：函式＝各頂點貼地（地面、圍牆），數字＝整棟抬升（建築）；`put()` 會自動貼地。
- 地面、標線要用 `cut='xy'`，沿地形格線切開後才會互相平行、不閃爍。
- 高差集中在牆體裡：公園路南側擋土牆、岔路矮牆、大排溝壁。改動這些牆的位置時，`lib_terrain.py` 的 `WALL_Y`、`BANK_Y`、`CANAL` 要一起改。
- 網頁端讀 `models/terrain.json`，內插方式與 Blender 相同；車輛姿態、步行、鏡頭、音源高度都由 `terrain.js` 的 `H()` 取得。
- 20 m 網格看不出牆與溝的細節，以下是依照片推估：擋土牆後方地面高度、岔路比公園路低約 1 m、大排深約 4 m、校門地坪 +0.8 m。道路在模型中拉直、往大埤路的距離有壓縮，高程是依對應的里程換算。

## 交通

`sim.js` 每 1/60 秒推進一次，不依賴 three.js；`view.js` 只負責把狀態畫出來。

| 檔案 | 內容 | 要擴充時 |
|---|---|---|
| `signals.js` | 號誌控制器：時相、黃燈、全紅、行人綠燈閃爍、尖峰／離峰計畫 | 在 `JUNCTIONS` 加時相、燈組或計畫 |
| `network.js` | 車道、停止線、站牌、路線、刷新規則 | 加車道 → 串成 `ROUTES` → 在 `SPAWNS` 加一筆 |
| `vehicle.js` | 車輛物理與駕駛：加減速、跟車、停等紅燈、靠站、方向燈、煞車燈 | 在 `CLASSES` 加車種性能 |

- 車道的 `line` 把停止線綁到「路口、燈組」，車輛只看這個，新車流會自動遵守號誌。
- `park_east`、`park_west` 是已通過測試、尚未啟用的公園路直行路線。在 `SPAWNS` 加上 `{ route: 'park_east', model: 'altis', max: 3, gap: [6, 15] }` 就會出現車流。
- 號誌燈的位置與所屬燈組在 `2_build_scene.py` 的 `SIGNALS`，停放車輛在 `PARKED`。
- 尚未實作轉彎車禮讓對向直行車。現有三條路線靠號誌時相錯開，不受影響；新增會與對向衝突的轉彎路線時要先補上。

## 音效

錄音（`web/public/audio/`，約 3 MB）加上程式合成。第一次開啟聲音時才下載與計算，約 2 秒。

- 錄音：公車引擎、車內行駛、城市底噪、遠處車流、風吹樹葉、夜間蟲鳴、校園人聲、冷氣室外機、側門、伸縮門拖動。
- 合成：鳥叫、方向燈、氣壓煞車、公車門、鐘聲、腳步、柵欄機、低頻風聲。

| 檔案 | 內容 | 要調整時 |
|---|---|---|
| `drive.js` | 由車速推算引擎轉速、檔位，並產生方向燈、煞車、車門事件 | 在 `ENGINES` 加車種 |
| `web/tools/sfx.py` | 錄音的裁切、無縫循環、頻段分工與響度，執行 `npm run sfx`（需 Python、numpy、ffmpeg） | 換素材或改 EQ |
| `synth.js` | 合成音的波形 | 改 `SOUNDS`、`BIRDS` 對應的項目 |
| `soundscape.js` | 音量、距離衰減、建築遮擋、都卜勒、鳥鳴與蟲鳴的時段 | 音量改 `MIX`，鳥種比重改 `BIRDS` |
| `index.js` | 開關、音量、瀏覽器播放限制 | |

- 原始錄音不在 git 內，`sfx.py` 預設讀取桌面的 `SFX-chosen` 資料夾，以檔名開頭的編號辨識。來源為 Sonniss GDC 2026 音效包：可商用、免署名，不可單獨販售原檔或用於訓練 AI。
- 公車引擎：怠速直接播放錄音；行駛是把錄音中每次燃爆切開，依轉速重新排列成 760、1000、1300 轉三段，再依車速淡化。單純加速播放會讓共鳴變尖，像摩托車。
- 環境聲分頻段避免混濁：車流 450 Hz 以下、城市 100～2000 Hz、樹葉 1 kHz 以上；公車靠近時整體退後。
- 校園人聲只取沒有單一人聲突出的片段並重疊打散（`sfx.py` 的 `KIDS`，單位秒），原錄音有外語。
- 樹葉與風聲使用和 `materials.js` 的 `wind()` 相同的陣風公式，修改時兩邊要一致。
- 行人號誌沒有提示音，與台灣一般路口相同。
- 轉彎警示音、鐘聲旋律與打鐘時間、鳥種都是推估，未經現場確認。

## 注意

- `2_build_scene.py` 會覆寫 .blend 與 .glb。要在 Blender 手動修改請另存新檔。
- 請保留物件名稱 `SG_*`、`Boom_Arm`、`BarrierBox`、`GateLeaf`、`SignalMast`、`SignalHead`、`PedHead`、`Veh_*`、`Wheel_*`、`BusLeaf*`、`名稱__L0/L1/L2`，以及材質名稱；網頁靠名稱對應 LOD、動畫與材質。
- 植物的頂點色是資料（R 遮蔽、G 擺動、B 相位），不是顏色。
- 太陽軌跡為了讓正面受光而調整過；實際校門朝北，多數時間是背光。
- 大埤路與公園路的間距經過壓縮；公車車長、右側與車尾塗裝、號誌秒數是推估值，車牌為虛構。
- 素材授權：Poly Haven，CC0。高程：內政部「2025年版全臺灣20公尺網格數值地形模型DTM資料」，政府資料開放授權條款第1版。道路中心線：© OpenStreetMap contributors，ODbL。
