# 祈年殿导演台

打开本目录 `index.html`（也可从仓库根目录运行 `python3 -m http.server 8000` 后访问 `/docs/director/`）。导演台使用 `docs/explore/models/hall.js` 中已有的离线轻量模型；不需要联网或后端。

左边是第一人称漫游取景：按住鼠标左键拖动转向、中键拖动平移视野、右键上下拖动前后移动相机（向上拖动前进）；W/S 前进后退、A/D 横移、方向键水平/俯仰转向、Q/E 调整高度、Shift 加速；松开按键即停在当前镜头。右边可修改焦距、画幅与高度，实时查看相同机位的 Three.js 近似构图。四个建议机位中，正面、侧面和台阶下以 `tools/daylight/shots.json` 现有机位为参考；斜后方是本工具新增的候选机位。网页取景不等于 Blender Cycles 的最终画质，模型也不等于测绘数据。

点击「拍摄」只下载 `tiantan-shot.py`，**不会在浏览器里启动 Blender**。将脚本放在任意目录，从仓库根目录运行：

```sh
python3 -m pip install -r requirements.txt
BLENDER=/path/to/blender python3 /path/to/tiantan-shot.py
```

需要 Python 3.10–3.12 与 Blender 5.3。若未搭好全殿，脚本会按 `docs/daylight/README.md` 的流程生成 `renders/director-hall/`；中断后可继续。Blender 在 CPU 上单帧渲染、使用 `shots.json` 中 `wide` 的默认程序化日光，输出到 `renders/director-hall/results/director-*/director.png`，同时写入 `shot.json` 保存机位、36 mm 传感器、画幅、采样、灯光与校验摘要。长边与取景比例按网页选项设置，不生成动画、不上传。正式尺寸建议先导出 960 像素小样核对构图再拍。

导演台使用 Noto Sans CJK SC 的离线字体子集（© 2010–2012 Google Corporation），以便缺少中文系统字体的浏览器也能显示界面。字体继续按 [SIL OFL 1.1](../../tools/assets/NotoSansCJK-LICENSE) 授权。
