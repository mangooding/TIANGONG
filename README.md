# 天宫·三十三天　TIANGONG / THE THIRTY-THREE HEAVENS

**96 秒　·　36 镜　·　24 帧/秒　·　2,304 帧　·　SDR BT.709　·　48 kHz 立体声**

> 一炷香，能走多远？

**[▶ 在线放映 · 直接观看《天宫·三十三天》](https://mangooding.github.io/TIANGONG/)**

网页版默认播放 1080p，点「开启声音」听配乐，也可切换 4K。若浏览器限制自动播放，点封面即可开始。网页版为流式播放优化了码率，原版成片可在下方下载。

**[诸天神仙录 · 33 天，72 张神仙卡](https://mangooding.github.io/TIANGONG/#immortals)**

播放时点「神仙卡」查看当前天境，或在「逐镜图录」里选一镜进入。名录可按方位和天境浏览，也能搜索名字、别称和信物。打开卡片可查看同驻神仙、跳回对应镜头，在线版还可保存单张 PNG。

四方三十二天的帝名据[《度人经》卷一](https://zh.wikisource.org/wiki/靈寶無量度人上品妙經/1)，离恨天的太上老君见[《西游记》第五回](https://zh.wikisource.org/zh-hant/西遊記/第005回)。其余 39 位按影片故事入驻。卡片中的信物、画像和小传均为艺术创作，图集使用 ImageGen 绘制。详见[天名与出处](research/三十三天.md)。

[下载 1080p 成片](https://github.com/mangooding/TIANGONG/releases/download/v1.0.0/TIANGONG_HD.mp4)　·　[下载 4K 成片](https://github.com/mangooding/TIANGONG/releases/download/v1.0.0/TIANGONG_4K.mp4)　·　[工程源码与素材](https://github.com/mangooding/TIANGONG/archive/refs/tags/v1.0.0.zip)　·　[三十三天的出处](research/三十三天.md)

![群仙朝天](art/31.png)

《地府》跟着一滴雨往下走。这一次，殿里燃着一炷香。烟过南天门，化作天河的水、织女的线、雨龙的须。兜率宫里，老君守着一炉火。镜头回到最初的殿里，一截香灰刚刚落下。

## 放映与图录

只看影片，可直接播放上方任一 MP4。使用放映室时，先下载并解压工程，或克隆本仓库。再从 [Releases](https://github.com/mangooding/TIANGONG/releases/latest) 下载所需的 MP4，保留文件名，放入 [output](output/) 目录。

用浏览器打开本地的 [index.html](index.html)。默认播放高清版，右上角切换 4K，保留播放位置。只下载 4K 版时请先切换到 4K。点“逐镜图录”或正在放映的镜名，可以查看原画或从选中镜头开始播放。图录打开时，影片暂停。关闭图录会恢复原先的播放状态。要用“无字 4K”，请先按 [UHD 目录说明](UHD/) 在本地生成静帧。

**TIANGONG / The Thirty-Three Heavens** follows a wisp of incense through 33 celestial realms. This repository includes the Python and OpenGL renderer, 36 source images, title plates, stereo soundtrack and offline player. Place the MP4 files from [Releases](https://github.com/mangooding/TIANGONG/releases/latest) in `output/`, then open `index.html` in a browser.

空格播放或暂停，左右键逐镜浏览，F 全屏，Esc 退出全屏或关闭图录。移动工程时请保留子目录及文件名。直接播放 MP4 也能看到天名和片尾。

| 起点 | 章节 | 镜号 | 画面 |
| --- | --- | --- | --- |
| 00:00 | 燃香 | 01 | 窗格、香头、一缕青烟 |
| 00:04.50 | 东方八天 | 02–09 | 南天门、天河、引鹤、愿牍、穿针、云机、浑天仪、云眼 |
| 00:28.50 | 南方八天 | 10–17 | 金乌、晨钟、天马、雷鼓、雨龙、甘霖、蟠桃园、仙实 |
| 00:46.50 | 西方八天 | 18–25 | 瑶池、玉桥、风袖、西王母、丹凤、鹊桥、琴露、昙花 |
| 01:04.50 | 北方八天 | 26–33 | 广寒、星井、天书、玉磬、太虚、朝天、龙柱、凌霄殿 |
| 01:22.50 | 离恨天与归程 | 34–36 | 兜率宫、落灰、片名 |

前 32 站取《度人经》四方天名，末站借《西游记》第五回的离恨天。天名与景物的配对、行程以及序号均为本片编排。见[天名与出处](research/三十三天.md)。

## 素材

- [art](art/) 有 36 张分别生成的 1672 × 941 原画及 [ImageGen 提示词](art/prompts.md)。动画由镜头运动、空间粒子、光影和转场构成，人物与建筑主体保留静帧造型。
- [UHD](UHD/) 是各镜中点的无字 PNG。[type](type/) 是透明字版。原画经 Lanczos 放大和细节增强，字版、光效、飞花、星流等在 3840 × 2160 合成，底图的原始细节精度低于 4K。
- [《一炷》](audio/score.wav) 是影片混音。[器乐原轨](audio/offering.wav) 由 Sound 为本片生成，采用弹拨、笛箫、弦乐和鼓声。风、雨、振响、翻页与落灰声由 [mix.py](src/mix.py) 按镜头时点合成。混音保留 48 kHz 双声道，写为 24 位 PCM。
- [src/edit.py](src/edit.py) 决定名字、时长和镜路。[src/cut.js](src/cut.js) 供离线页读取，两者通过脚本同步。影片中 01 到 33 是天境序号，图录的 01 到 36 是镜号。
- [camera.frag](src/camera.frag) 处理镜头、雾层、闪电、炉火、落灰与转场。[flight.vert](src/flight.vert) 和 [flight.frag](src/flight.frag) 绘制粒子。[letters.frag](src/letters.frag) 合成字版。

## 本地重建

观看无需安装依赖。重建需要 Python、桌面 OpenGL 3.3、FFmpeg 和 ffprobe。工程随附成图、噪声纹理、字版与混音，无需模型、密钥或联网生成。以下命令在本目录中运行。

```powershell
python -m pip install --target .lib -r requirements.txt
python -B src/render.py proof --only 1 2 16 27 34 35 36
python -B src/render.py master
python -B src/finish.py
python -B src/finish.py --check
```

已有成片默认受保护。如需重建并替换，分别在 `master` 命令与高清转换命令末尾加 `--replace`。每个镜头编码完成后保存在 `work/master-3840`。同一版素材和参数的渲染中断时，使用 `python -B src/render.py master --resume` 续做。修改素材、渲染程序或时间表后应重新渲染，避免复用旧镜头。分镜只编码一次，拼接时直接复制视频流。高清版由 4K 版缩小并复制音轨。

| 操作 | 命令 |
| --- | --- |
| 只重建选中镜头的无字静帧 | `python -B src/render.py stills --only 2 31` |
| 重新导出时间表 | `python -B src/edit.py` |
| 重新排字，需 Windows 华文中宋与 Times New Roman | `python -B src/typeplates.py` |
| 从固定随机种子重建光影纹理 | `python -B src/noise.py` |
| 重新混音，随后只替换两版成片音轨 | `python -B src/mix.py`，再运行 `python -B src/finish.py --rescore` |

## 许可与署名

本项目的播放器 `index.html`、`immortals/` 下的 JS 与 CSS、`src/` 中的程序和着色器按 [MIT 许可证](LICENSE) 开源。播放器和渲染器改编自 mangooding 的 [DIFU](https://github.com/mangooding/DIFU)，保留了原版权声明。

影片、原画、神仙卡画稿与小传、字版、音乐和文字资料随项目公开，供观看、研究与复现。上述代码许可不延伸至这些素材。其他使用请联系 [mangooding](https://github.com/mangooding)。
