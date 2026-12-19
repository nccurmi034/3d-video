# 3d-video
30 秒 N700S 新幹線列車影片（5 場景：台北、信義、阿里山、日月潭、墾丁）。
- `blender/`：Blender 5 Cycles 版（build.py 建場景、final_hq.py 渲染）
- `realtime/`：Three.js 即時渲染版（drive.py / runall.py 逐格輸出 JPEG，再用 ffmpeg 合成）
- `audio/`：numpy 合成音效與配樂（mk.py、bgm.py）
- `post/`：HUD 後製
- `videos/`：目前成品
待辦：5 張投影片標題/副標字幕（標楷體）、Blender 版 720 格渲染（進度約 213/720）。

## 晨曦列車 N700S Dawn

`videos/N700S_Dawn.mp4` 為獨立的 Three.js 動畫，採用虛構的城市、山林與跨湖高架路線。1920 × 1080，24 fps，30 秒。

在 Windows 安裝 Node.js、Python、Chrome 與 FFmpeg，讓 ffmpeg 可從命令列執行。於專案根目錄執行以下指令可重新產生影片，會覆寫同名輸出。

```powershell
Push-Location realtime
npm.cmd install --no-package-lock
Pop-Location
python -m pip install playwright numpy scipy
python realtime/dawn.py
```

列車模型在 `realtime/src/express.js`，場景與攝影機在 `realtime/src/dawn.js`，音樂和行車聲在 `realtime/score.py`。可用 `python realtime/dawn.py 24 170 480` 單獨渲染指定影格到 `realtime/frames_dawn/`。
