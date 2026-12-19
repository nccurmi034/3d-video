# 3d-video
30 秒 N700S 新幹線列車影片（5 場景：台北、信義、阿里山、日月潭、墾丁）。
- `blender/`：Blender 5 Cycles 版（build.py 建場景、final_hq.py 渲染）
- `realtime/`：Three.js 即時渲染版（drive.py / runall.py 逐格輸出 JPEG，再用 ffmpeg 合成）
- `audio/`：numpy 合成音效與配樂（mk.py、bgm.py）
- `post/`：HUD 後製
- `videos/`：目前成品
待辦：5 張投影片標題/副標字幕（標楷體）、Blender 版 720 格渲染（進度約 213/720）。
