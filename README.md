# Standup Studio · 单口动画小剧场

把一件小事写成一段中文单口，给讲述者一支话筒、一位看着表的观众，和半秒钟说出最后一句话的时间。

<img align="right" width="234" src="docs/preview.gif" alt="原创短剧《运动搭子》的无声动画预演，机器人讲述手表督促自己去拿蛋糕的故事">

**这是一个 Codex Skill，也能作为独立的本地渲染器使用。**

你可以只写稿、试音、修几句含糊的配音，或者交付带字幕和章节的竖屏动画。自带红幕舞台、表情、手势、近景、手机道具和盖章效果。无需下载美术素材。

**试一试**

> 用 $standup-studio 把“智能手表监督我运动，结果让我半夜去拿了蛋糕”写成 30 秒的单口。先出无声预演，最后一个词说出口时再盖章。

> 用 $standup-studio 把我这三条录音做成一场小剧场。第二段换近景，留半秒再接笑声。先挑出所有带数字的句子给我听。

**谁来配音？** 安装 Skill 后，Codex 可以使用你账号中可用的语音工具，也可以接收手机录音。项目本身不附带语音模型、私人声线或笑声。右侧为无声示例。

<br clear="right">

## 安装到 Codex

在 Codex 中发送下面这句。

```text
用 $skill-installer 从 liweican1992/standup-studio 安装 skills/standup-studio
```

也可以在本地克隆仓库，复制整个 [skills/standup-studio](skills/standup-studio) 目录到自己的技能目录。新会话中使用 `$standup-studio`。

## 第一次做有声版

**有 Sound**　把下面这句发给 Codex，先试清晰度，再决定表演力度。你也可以指定自己配置好的其他配音工具。

> 用 $standup-studio 和我账号里的 Sound，试配《运动搭子》里“还差三十步”到“请继续保持”这一段。普通话说清楚，平时松弛，突然着急。先听难词，保留同一个声音，录好后做成竖屏视频。

**用手机录音**　分别录下“我请了个私人教练。”“二十四小时，贴身服务。”“一块手表。”把三个文件按顺序交给 Codex，再发下面这句。这个示例按每条录音的实际长度排字幕，无需手填时间码。

> 用 $standup-studio 的 first-show 模板，依次用我这三条录音，第二句之后留半秒，最后一句再盖章，给我 MP4 和字幕。

[配音操作与三条录音模板](skills/standup-studio/references/voice.md) · [普通话试音与返修](skills/standup-studio/references/diction.md)

## 快速预演

下面是 macOS 或 Linux 的命令。先准备 Python 3.12、带 libx264 和 AAC 的 FFmpeg、ffprobe 及中文字体（如苹方或 Noto Sans CJK SC）。渲染时可以断网。

```sh
git clone https://github.com/liweican1992/standup-studio.git
cd standup-studio
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r skills/standup-studio/requirements.txt
python skills/standup-studio/scripts/render.py skills/standup-studio/assets/demo.json --preview --out build/rehearsal
```

打开 `build/rehearsal/rehearsal.mp4`。重跑时换一个新的输出目录。示例在 [demo.json](skills/standup-studio/assets/demo.json)，台词、时间、姿势和视觉笑点都能改。

## 带上自己的声音

在仓库之外新建工作目录，存入录音和 [有声清单](skills/standup-studio/references/render.md)。下面假设清单路径是 `../my-set/show.json`。

```sh
python skills/standup-studio/scripts/render.py ../my-set/show.json --check
python skills/standup-studio/scripts/render.py ../my-set/show.json --out ../my-set/v1
python skills/standup-studio/scripts/listen.py ../my-set/v1 --out ../my-set/listen-v1
```

成片是 **720 × 1280、24 fps、H.264 + AAC**。同目录的 SRT 和 JSON 保留时间轴。脚本会按录音时长拼接并检查音画参数，逐句起点需要按实录标注。口型根据人声音量开合。笑声单独混入，不驱动嘴型。

听验工具从导出的 MP4 切出逐句音频，在句子两侧多留一点声音，方便辨认句尾是否被吞掉。它不会自动评判普通话。具体做法见 [普通话试音与返修](skills/standup-studio/references/diction.md) 和 [表演与改稿](skills/standup-studio/references/performance.md)。

## 验证

在仓库根目录运行 `python -m unittest discover -s tests -v`。测试会生成临时音频，覆盖字幕时序、章节位置、笑声与口型分离、文件边界、听验切片与实际编码。合成测试信号只用于技术验证。

分享作品前请分别确认台词、音色和素材的使用范围。不要将真实聊天、未经许可的录音或云服务返回的私有文件提交到公开仓库。
