# 新电脑出片步骤

由 Codex 执行。先定位随本文件安装的 scripts 和 requirements.txt。命令里的 SKILL 代表技能目录的绝对路径，WORK 代表本次项目目录的绝对路径，替换后运行。目录名可以含空格。切勿把用户台词拼进 shell、PowerShell 或 Python 命令，先写入普通文本文件。

## 一条命令做本地版

工作目录中保存 lines.txt，每行只放演员要说的短句，优先控制在 8–22 字。演员名、标题、动作、舞台指示另存。下面命令在有 uv 的环境运行，首次可能要联网下载 Python 和依赖，安装在隔离环境里。

```sh
uv run --no-project --python 3.12 --with-requirements "SKILL/requirements.txt" python -X utf8 "SKILL/scripts/make_video.py" "WORK/lines.txt" --title "今天谁加班" --out "WORK/cut-1"
```

没有 uv 时，选已安装的 Python 3.12。用以下任一方式创建项目虚拟环境，或复用已经备好依赖的环境。只对新建环境执行安装，不修改全局 Python。

**macOS 与 Linux**

```sh
python3.12 -m venv "WORK/.venv"
"WORK/.venv/bin/python" -m pip install -r "SKILL/requirements.txt"
"WORK/.venv/bin/python" -X utf8 "SKILL/scripts/make_video.py" "WORK/lines.txt" --out "WORK/cut-1"
```

**Windows PowerShell**

```powershell
py -3.12 -m venv "WORK/.venv"
& "WORK/.venv/Scripts/python.exe" -m pip install -r "SKILL/requirements.txt"
& "WORK/.venv/Scripts/python.exe" -X utf8 "SKILL/scripts/make_video.py" "WORK/lines.txt" --out "WORK/cut-1"
```

同样的解释器也可以执行 [render.py](render.md) 和 [listen.py](diction.md)。已有分段录音或 Sound 配音时，改用 render.py 和有声 JSON。不必另外合成一套系统语音。

## 如何判断结果

- 默认 `--voice auto` 在 macOS 调用 say 的 Tingting，在 Windows 调用桌面 System.Speech 可见的 zh-CN 语音。音频保存在本机。它是逐句系统合成音，表演感有限。Linux 的本地快捷路径默认无声，带录音的清单仍可生成有声版。
- 成功配音输出 show.mp4。某一句失败就放弃整套系统录音，输出有“无声预演”标记的 rehearsal.mp4。无声版不代表配音已完成。明确要求有声且不接受预演时使用 `--voice system`，语音不可用时会报错。需要跳过语音时用 `--voice silent`。
- 两种视频都带画面字幕。另有 captions.srt、plan.json 和 source/show.json。检查文件、抽看首尾和包袱，再听人名与数字。缺音时交代原因，禁止用空音轨冒充配音。保留旧输出，重跑时换目录。
- 没有中文字体时，优先找本机已经安装的中文字体，通过 `--font "字体文件绝对路径"` 指定。缺字优先去掉非必要表情或使用覆盖完整的字体。检查 Python 版本、依赖下载、字体与编码器的具体异常后再重试。无法创建文件的纯聊天环境需要换到有工作区和终端权限的 Codex 会话。
