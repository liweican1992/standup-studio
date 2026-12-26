# 本地渲染

推荐 Python 3.12 和覆盖全片文字的字体。requirements.txt 提供编码和检查工具，常见平台不需要另装 FFmpeg。首次使用读 [新电脑出片步骤](start.md)。以下命令在技能目录运行，解释器使用单独虚拟环境。可在项目工作目录建立环境，避免修改安装目录。

```sh
python3.12 -m venv /path/to/work/.venv
source /path/to/work/.venv/bin/activate
python -m pip install -r requirements.txt
python scripts/render.py assets/demo.json --preview --check
python scripts/render.py assets/demo.json --preview --out /path/to/work/preview
```

`--preview` 输出带“无声预演”标记的 rehearsal.mp4，始终静音。示例的口型为示意，真实语音用干声音量驱动。渲染不需要在线账户。建议先看示例，再把自己的清单和录音放在同一个工作目录中。

## 最小有声清单

下例要求同目录里有一段实际说出这两句的 voice.wav，第二句话在录音的 2.1 秒开始。时间用秒，录音从开头使用到文件结尾。可用 WAV、MP3、M4A、FLAC、OGG 或 AIFF。每段最多 10 分钟，整场含停顿最多 30 分钟。音频会载入内存，较长专场建议分幕导出。

```json
{
  "title": "深夜训练",
  "beats": [
    {
      "chapter": "第一课",
      "audio": "voice.wav",
      "pause": 0.8,
      "cues": [
        {"at": 0, "text": "刚咬第一口，手表说，", "pose": "phone"},
        {"at": 2.1, "text": "请继续保持。", "mood": "punch", "stamp": "目标达成"}
      ]
    }
  ]
}
```

- 每个 beat 的第一条 cue 从 0 开始，其余 at 严格递增，全部相对本段录音。开头长静音先修剪。末句之后可用 pause 留空，默认 0.35 秒。正式渲染要求每段有音频，音频长度优先于预演估算的 duration。
- 每条 cue 的 text 是实际说出的短句。不要加入指令。mood 可用 talk、dry、smile、angry、punch，pose 可用 rest、open、point、phone。card 展示短提示，stamp 强调结果，二选一或都不用。每个提示显示至下一条 cue。给包袱单开一条 cue 才不会提前揭底。
- 可给 beat 加入 `"effects": [{"audio":"laugh.wav","at":3.2,"gain_db":-12,"audience":true}]`。仅使用有权使用的本地音效。笑声可以延续到 pause 里，超过总时长时会报错。提示音用 audience 为 false。人声期间音效自动降低，笑声不驱动嘴型。无音效就省略整个字段。
- 时间与文件路径写在清单中。只读取清单目录及其子目录的本地音频。字体缺字时安装 Noto Sans CJK SC 或加 `--font /path/to/font.otf`，字体合集默认第一款。有些表情符号和罕用字没有适配字形。

```sh
python scripts/render.py /path/to/work/show.json --check
python scripts/render.py /path/to/work/show.json --out /path/to/work/show-v1
```

输出目录必须是新路径。show.mp4 是 720×1280、24 fps、H.264、48 kHz 单声道 AAC，带画面字幕与可选章节。如首个章节标在第二段或更晚，脚本会用标题补一个片头章。另存 captions.srt、plan.json，可给后期校时。脚本自动检查编码、帧数、音画时长、章节时间和标题并解码全片。字幕是人工对齐的清单，脚本不推断字词、不测错读，也没有自动响度达标承诺。正式使用前按 [发音检查](diction.md) 核对。
