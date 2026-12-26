# Codex 毒舌锐评

**让那个陪你改了几十版的 AI，拿一次麦克风。**

<img align="right" width="234" src="docs/preview.gif" alt="虚构脱口秀《每天一次》无声预演，Codex 吐槽一位忙着给自己写防加班程序的用户">

把下面这句话扔给 Codex。

> 用 $standup-studio 根据你对我的了解，狠狠锐评我。别只看最近的聊天。说完你自己上台，把这事儿讲成一段脱口秀，直接给我带字幕的 MP4。

它会先挑出你说过的话和后来做过的事，抓住一个最难解释的矛盾，当面吐槽。然后，Codex 以亲历者的身份，把它演成一段有铺垫、有反转、有回扣的中文单口。

**默认交付视频。** 在能执行本地脚本的 Codex 工作区，Skill 会写稿、选音源、渲染并检查 MP4。只想看字就加一句“只给文字”。没有可用的中文语音时，会交付明确标注的无声动画预演。

[安装或更新](#安装或更新) · [换电脑后只收到文字](#换电脑后只收到文字) · [配音选择](#配音选择)

## 比如，有人想早点下班

以下是虚构示例。

**你跟 Codex 说过的话**

> “写个小工具，晚上十一点强制锁屏，我想早点下班。”
>
> “有个故障，我进不去了。”
>
> “加个再干五分钟。一天只能点一次。”

**第一轮，毒舌锐评**

你对自律的要求是真他妈高。十一点锁屏，十一点零一报故障。程序上岗六十秒就挨了投诉，投诉理由是它干了你招它来干的事。

**第二轮，Codex 上台**

> 他让我加个按钮，再干五分钟。他还特意嘱咐我，“一天只能点一次。”
>
> 我还挺感动。后来我就想，五分钟到了他能怎么办？
>
> 我脑子里都出画面了。他把鼠标往右下角一挪，把电脑日期，往后调了一天。
>
> 各位，今天是十二月一号。刚才他电脑弹了个窗。
>
> “元旦快乐。”

[看完整段子和改稿过程](skills/standup-studio/references/roast.md)

<details>
<summary>只有两条聊天也能写吗？再看一段《开箱器》</summary>

**虚构聊天**　“周末提醒我别买没用的东西。”“给我找个最便宜的全自动开箱器。”

**锐评**　你省钱最狠的地方，是连劝你别买东西的人，都得兼职给你比价。

**Codex 上台**

> 我脑补了一下，周六，开箱器到了。他拿剪刀拆开，插上电，坐那儿等。
>
> 我说，哥，今天可别买没用的东西。
>
> 他看了一眼那台机器。
>
> 我赶紧把提醒撤了。他今天要不再买点儿什么，昨天那玩意儿就真他妈没用了。

</details>

<br clear="right">

## 安装或更新

把这句发给 Codex，安装后重新启动 Codex。

```text
用 $skill-installer 从 liweican1992/standup-studio 安装 skills/standup-studio
```

也可以把 [skills/standup-studio](skills/standup-studio) 整个目录复制到你的技能目录。调用名是 `$standup-studio`。只写文字无需视频依赖。渲染需要能运行脚本的工作区、中文字体和 Python 环境。首次安装依赖可能需要联网，已备好的本地渲染环境可以离线运行。

## 换电脑后只收到文字

旧版的默认任务到台本就结束。仓库更新不会替换另一台电脑里的本地副本。把这段发给那台电脑的 Codex。

> 从 liweican1992/standup-studio 的 main 分支更新 skills/standup-studio。先检查实际加载路径，保留本地修改和备份，避免两份重名技能。确认安装目录里有 scripts/make_video.py，默认提示词包含 MP4。

重新启动 Codex，开一个新会话。把已有台词附上，或者直接试一句。

> 用 $standup-studio 吐槽我。我每周花两小时维护一张节省时间的表。给我一段 30 秒脱口秀，直接渲染 MP4，检查后把文件发给我。

若仍无法出片，先确认会话有本地文件和终端权限，再看具体报错。Codex 可以按 [新电脑出片步骤](skills/standup-studio/references/start.md) 解决依赖、中文字体和语音问题。

## 想让它再狠点？

- **找老账**　“看看更早的例子，挑一件我当时振振有词、后来亲自打脸的事。别拿通用的完美主义糊弄我。”
- **只要锐评**　“就骂三句，每一句都得有件具体的事。换个人名也成立的，删掉。”
- **写成专场**　“刚才第二条我认。你就从那个受害者的角度讲三分钟。先替我解释，最后用我的原话把我堵死。”
- **给朋友看**　“保留包袱，隐去真名、公司和项目细节，写成一段能发群里的版本。”

Skill 只能用当前环境允许访问的材料，安装不会自动获得你的全部聊天记录。缺少历史时，贴两三段你愿意分享的对话就能开始。公开仓库只提供虚构示例。你的段子由你决定是否分享。

## 配音选择

- **已有录音或指定声线**　直接把录音交给 Codex，或按所用工具的要求授权选声。
- **自然配音**　如果会话能用 Sound，优先试配最难的二十秒，再用同一个声音完成全片。私人声线和账号权限不会随 Skill 迁移。
- **本地系统配音**　没有云配音和录音时，快捷脚本尝试 macOS 的 Tingting 或 Windows 桌面语音中已安装的普通话声音。系统朗读的表演感有限。
- **无声预演**　Linux 上未提供音源，或系统语音不可用时，快捷脚本仍能生成带字幕、口型示意和“无声预演”标记的 MP4。若只接受指定声音，明确告诉 Codex 不要换声。

[手机录音三句上手](skills/standup-studio/references/voice.md) · [普通话试音与返修](skills/standup-studio/references/diction.md) · [舞台表演](skills/standup-studio/references/performance.md)

## 用自己的台词直接渲染

已安装 uv 时，从仓库根目录执行以下命令。在已被 Git 忽略的 private 目录准备 UTF-8 格式的 lines.txt，每行写一句要念的台词。只有台词就能用，无需自己标时间码。

```sh
uv run --no-project --python 3.12 --with-requirements skills/standup-studio/requirements.txt python -X utf8 skills/standup-studio/scripts/make_video.py private/lines.txt --out build/cut-1
```

有声版打开 `build/cut-1/show.mp4`，无声版打开 `build/cut-1/rehearsal.mp4`。另有字幕、时间轴和可修改的 source/show.json。重跑用新目录。传入 `--voice system` 会在缺少本地中文语音时报错，`--voice silent` 会跳过配音。使用 uv 或虚拟环境安装的依赖提供 FFmpeg 和视频检查能力，无需全局配置 PATH。

没有 uv 的用户见 [macOS、Linux 和 Windows 安装命令](skills/standup-studio/references/start.md)。下面的高级用法假定已在虚拟环境中安装 requirements.txt。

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

在仓库根目录运行 `python -m unittest discover -s tests -v`。测试会生成临时音频，覆盖无系统 FFmpeg 时的渲染、缺少配音时的预演、字幕时序、章节位置、笑声与口型分离、文件边界、听验切片与实际编码。合成测试信号只用于技术验证。

分享作品前请分别确认台词、音色和素材的使用范围。不要将真实聊天、未经许可的录音或云服务返回的私有文件提交到公开仓库。
