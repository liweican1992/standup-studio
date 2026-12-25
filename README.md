# Codex 毒舌锐评

**让那个陪你改了几十版的 AI，拿一次麦克风。**

<img align="right" width="234" src="docs/preview.gif" alt="虚构脱口秀《每天一次》无声预演，Codex 吐槽一位忙着给自己写防加班程序的用户">

把下面这句话扔给 Codex。

> 用 $standup-studio 根据你对我的了解，狠狠锐评我。别只看最近的聊天。说完你自己上台，把这事儿讲成一段脱口秀。

它会先挑出你说过的话和后来做过的事，抓住一个最难解释的矛盾，当面吐槽。然后，Codex 以亲历者的身份，把它演成一段有铺垫、有反转、有回扣的中文单口。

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

## 安装

把这句发给 Codex，安装后重新启动 Codex。

```text
用 $skill-installer 从 liweican1992/standup-studio 安装 skills/standup-studio
```

也可以把 [skills/standup-studio](skills/standup-studio) 整个目录复制到你的技能目录。调用名是 `$standup-studio`。**写锐评和脱口秀只需 Codex**，不需要安装 Python、FFmpeg 或配音插件。

## 想让它再狠点？

- **找老账**　“看看更早的例子，挑一件我当时振振有词、后来亲自打脸的事。别拿通用的完美主义糊弄我。”
- **只要锐评**　“就骂三句，每一句都得有件具体的事。换个人名也成立的，删掉。”
- **写成专场**　“刚才第二条我认。你就从那个受害者的角度讲三分钟。先替我解释，最后用我的原话把我堵死。”
- **给朋友看**　“保留包袱，隐去真名、公司和项目细节，写成一段能发群里的版本。”

Skill 只能用当前环境允许访问的材料，安装不会自动获得你的全部聊天记录。缺少历史时，贴两三段你愿意分享的对话就能开始。公开仓库只提供虚构示例。你的段子由你决定是否分享。

## 把段子做成视频

想看 Codex 站上红幕舞台，再接着说下面这句。

> 把刚才那段做成竖屏机器人脱口秀。用我账号里的 Sound，普通话咬字清楚，平时松弛，吐槽到一半突然破防。先试最难的二十秒，听准了再做全片。

Skill 可使用你自己配置的语音工具，也能接收手机录音。它不附带语音模型、私人声线和笑声。没有音源时可以先看无声预演。上方动画就是《每天一次》的无声短版。

[手机录音三句上手](skills/standup-studio/references/voice.md) · [普通话试音与返修](skills/standup-studio/references/diction.md) · [舞台表演](skills/standup-studio/references/performance.md)

## 本地渲染示例（可选）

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
