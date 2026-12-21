<p align="center">
  <img src="docs/banner.svg" alt="live2dskill · 让一张立绘动起来 · Codex Skill for Keshin2D" width="100%">
</p>

<p align="center">
  <b>简体中文</b> · <a href="README.en.md">English</a>
  <br>
  <a href="#成品预览">MiMo 演示</a> · <a href="#安装">安装</a> · <a href="#第一次使用">上手</a> · <a href="#直播与录屏">OBS</a> · <a href="#导入-vtube-studio">VTube Studio</a>
</p>

**把一张立绘做成 2D 虚拟主播，放进 OBS，或导入 Steam 版 VTube Studio。**

让角色转头、眨眼、对口型。装好 Skill 后，给 Codex 一句话：

```text
按 $live2dskill 做，素材在：素材/小夏
```

| 用途 | 输出文件 |
| --- | --- |
| [OBS](#直播与录屏) | 透明浏览器源、场景集合 `.json` 和独立遥控器 |
| [VTube Studio](#导入-vtube-studio) | 运行模型 `.moc3`、`.model3.json`、贴图、表情与动作文件 |
| [工程](#操作界面与交付文件) | Keshin2D `model.json`、分层透明 PNG 和制作参数 |

**26 种表情 + 8 种口型** · 九方向截图 · 帧率报告<br>
界面：简体中文 / English / 日本語

## 成品预览

<p align="center">
  <a href="docs/mimo-demo.webp"><img src="docs/mimo-demo.webp" width="400" alt="MiMo 兔娘科技版实拍：怀抱白兔，跟随动作转头、眨眼、切换表情和口型"></a>
  <br>
  <b>MiMo 兔娘 · 科技版</b>　·　16 秒无声演示
  <br>
  <a href="https://github.com/chensichen0813-glitch/live2dskill/raw/refs/heads/main/docs/mimo-demo.mp4"><b>高清 MP4（60 fps）</b></a> · <a href="docs/mimo-expressions.png"><b>34 组表情口型图</b></a>
  <br>
  <sub>角色设计与立绘：<a href="https://space.bilibili.com/4168597">@甶丶</a> · 非商业动画改编</sub>
  <br>
  <sub><a href="https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans">CC BY-NC-SA 4.0</a> · <a href="#致谢与许可">来源与改动</a></sub>
</p>

这段演示录自 MiMo 的实际运行画面。科技版立绘拆成了 **113 张透明 PNG**，眉眼、嘴形和发束可以分别控制。转头时，兔耳与双马尾跟着摆动，发夹也随发束移动。高清版保留了完整的 **960 帧**。

**同一角色的实测**：在 OBS Studio 33.0.3 里用遥控器切换「心动」、眨眼和 O 口型，临时浅灰底能透过发丝间隙。Steam 版 VTube Studio 1.35.10 成功载入模型，自动配置了 14 个追踪映射，可在关闭摄像头的情况下播放 `Hello` 动作。

## 安装

**推荐：复制这段话发给 Codex。** 它会从本仓库安装技能子目录。

```text
请用 $skill-installer 从 GitHub 安装：
仓库：chensichen0813-glitch/live2dskill
路径：skills/live2dskill
```

在新对话里输入 `$live2dskill`，选择 **虚拟主播制作 · live2dskill**。找不到时，重启 Codex 再试。

<details>
<summary><b>手动安装</b> · 下载 ZIP，复制一个文件夹</summary>

1. 在本页点 **Code → Download ZIP**，完整解压。
2. 找到 [`skills/live2dskill/`](skills/live2dskill)，把里面带有 `SKILL.md` 的 **整个 live2dskill 文件夹** 复制到下表任选一个位置。已有同名目录时先备份自己的改动。
3. 检查最终路径。最常见的问题是多套了一层目录，或者只复制了 `SKILL.md`。

| 使用范围 | 最终应当看到的文件 |
| --- | --- |
| 当前用户的所有项目 | `~/.agents/skills/live2dskill/SKILL.md` |
| 仅当前项目 | `<项目根目录>/.agents/skills/live2dskill/SKILL.md` |

Windows 下 `~` 代表用户主目录。还应保留同级 `agents/`、`assets/`、`references/`、`scripts/`。详见 [Codex 技能发现规则](https://learn.chatgpt.com/docs/build-skills)。

</details>

## 第一次使用

### 1. 先跑示例，不花出图额度

在 Codex 中打开一个独立工作区，发下面这句。已有 Keshin2D 制作工程时，直接打开包含它的工作区。

```text
用 $live2dskill 检查环境。
缺源码时克隆指定版本的 Keshin2D，
依次应用简中和直播补丁，启动示例。先不传图或生成。
```

浏览器打开后，移动鼠标看角色转头，按 **3** 试试开怀，再按 **1** 回到自然表情。主面板和遥控器顶部都能切换语言。想先试动作，也可以打开[上游日文示例](https://rotejin.github.io/Keshin2D/)。

### 2. 放入自己的角色图

优先选正脸清楚、五官无遮挡、头发和配饰完整的图片。有多张图时，把同一套服装的正面图、侧面图和细节图放在一起。

```text
按 $live2dskill 做，素材在：素材/小夏
```

也可以直接给一张图，例如 `素材/小夏/正面.png`。中文路径可以用。相对路径从当前工作区算起。

> **生成前会确认用量。** 完整角色通常要生成约 **40–50 张**部件图和候选图，耗时数小时。绘图会把选定的参考图和中间图发送给 OpenAI，并消耗账号额度。可以先要求只检查素材。新一批角色单独确认授权。

### 3. 打开成品

以角色 `xia` 为例。想先看本地效果，解压 `xia-OBS.zip` 后双击 **`start.bat`**；在制作工程里用 `start_xia.bat`。保留启动窗口，使用完毕后按 `Ctrl+C` 关闭。

| 想试什么 | 怎么操作 |
| --- | --- |
| 转头、眨眼 | 移动鼠标或点「自动演示」；点「鼠标」切回 |
| 换表情 | 按 `1`～`8` 快捷切换，展开「更多表情与口型」查看全部 |
| 试口型 | 点「口型演示」无声试播；需要跟随声音时勾选「麦克风口型同步」 |
| 调整构图 | 拖动画面、滚轮缩放，双击还原；按 `H` 隐藏或显示面板 |

## 直播与录屏

解压 `xia-OBS.zip`，想把角色放到游戏画面右下角，可以这样做：

1. 在 Windows 双击 **`Start-OBS.bat`**，保持启动窗口打开。
2. 在 OBS 里添加[浏览器源](https://obsproject.com/kb/browser-source)，关闭「本地文件」，把 **`OBS-URL.txt`** 的链接粘到 URL 栏。建议宽高 1080 × 1080，勾选自定义帧率并设为 60。也可以用「场景集合 → 导入」加载 `OBS-Scene.json`，得到一个独立场景。
3. 把角色源放到游戏画面上方，拖到右下角。另开 **`Controls.html`**，点「眨一眼」或「心动」，观众只看到透明背景上的角色。

如果启动窗口显示了不同的端口，按它打印的两个地址更新角色源和遥控器。用完后在窗口按 `Ctrl+C` 停止本地服务。

## 导入 VTube Studio

1. 打开 [Steam 版 VTube Studio](https://store.steampowered.com/app/1325860/VTube_Studio/)，从模型选择菜单打开 [`Live2DModels` 文件夹](https://github.com/DenchiSoft/VTubeStudio/wiki/Loading-your-own-Models)。
2. 解压 **`xia-VTubeStudio.zip`**，把整个 `xia_Keshin2D` 文件夹放进去。保留贴图、`expressions/`、`motions/` 的相对位置。已有同名模型时，为新版换个名称重新导出，保留原来的热键和设置。
3. 选择新模型并运行 **自动配置（Auto-Setup）**。首次显示 **No Icon** 时，点「模型设置」右上角的图标，选择 `icon.png`。
4. **不用摄像头就能试播**：在「模型设置 → 选择待机动画（当失去捕捉时）」中选 `Hello`，例如设为 2 秒。也可以用「播放动画」热键触发 `motions/Hello.motion3.json` 的 6 秒动作。
5. 用「开启/关闭表情」给 `expressions/*.exp3.json` 分配快捷键。表情预设会固定眉眼，口型预设会接管嘴形。清除表情后恢复实时驱动。

**导出范围**：适合用本流程完成的分层角色，需具备左右眼关键图、嘴部关键图和 34 组预设。导出器从 27 个头部姿态采样，重新构建网格、变形和眼口参数。大幅转头时，完整颈部的上沿跟随下巴，衣领保持原位。产物是可运行的模型；在 Live2D Cubism Editor 里继续编辑所需的 `.cmo3` 工程需另做。Keshin2D 的演出视频、特殊手势和 Q 版变身保留在原工程。

## 换个角色

每个角色独立保存。替换路径即可复用同一套流程，眼睛的位置、发束和配饰会按新图重新测量。

| 场景 | 可以直接这样说 |
| --- | --- |
| 先判断适不适合制作 | `用 $live2dskill 看看素材/阿澄，选出最合适的正面图。只检查，不上传、不生成。` |
| 让 Codex 代选造型 | `按 $live2dskill 做，素材在：素材/阿澄。用蓝色外套那套，基准图和发型由你选。` |
| 修改已有角色 | `用 $live2dskill 调整 xia 的刘海，向右转时别遮住眼睛。保留旧版，先别重新出图。` |
| 只导出已有角色 | `用 $live2dskill 将 xia 导出到 OBS 和 VTube Studio，保留原模型，不重新出图。` |
| 只做验收 | `用 $live2dskill 验收已有角色 xia，给我 34 组预设、九方向截图和帧率报告。` |

## 操作界面与交付文件

GitHub 的 **Download ZIP** 提供 Skill 源码和演示素材。制作自己的角色后会生成两份独立的 ZIP；[Keshin2D](https://github.com/rotejin/Keshin2D) 的工作稿和验收记录另外保留。

| 文件 | 用途 |
| --- | --- |
| `xia-OBS.zip` | 独立预览、OBS 浏览器源、场景集合与 34 键遥控器 |
| `xia-VTubeStudio.zip` | 运行模型、图集、34 份 `.exp3.json` 表情与口型、试播动作和模型图标 |
| `models/xia/model.json` | 模型配置，记录部件位置、变形和摆动参数 |
| `models/xia/parts/*.png` | 眉眼、嘴形、头发、服装等透明部件。迁移到另一个 Keshin2D 工程时，复制整个 `models/xia/` 目录 |
| `expressions.json` | 26 种表情和 8 种口型的名称、标识与参数 |

- **继续修改**：保留制作工程中的 `partsgen/chars/xia/char.json` 和工作稿，用于补画、重新绑定和导出。
- **验收结果**：34 张预设图、9 张转头图、帧率报告 `report.json` 和原始采样，目标为 60 fps。

### 操作面板

<p align="center">
  <img src="docs/viewer-zh.png" width="860" alt="中文面板实拍：小水母示例，左侧是操控、口型、表情和手势按钮">
  <br>
  <sub>「小水母」示例 · <a href="docs/viewer-en.png">查看英文面板</a> · 角色与原作 © ろてじん · <a href="skills/live2dskill/assets/Keshin2D.LICENSE">MIT</a></sub>
</p>

MiMo 的 8 个独立口型为 A / I / U / E / O、微张、圆唇、露齿。手势和 Q 版变身取决于具体模型。页首小向导是独立的 SVG 动画。

## 环境与手动命令

| 阶段 | 需要准备 |
| --- | --- |
| 查看运行包 | Python 3.8+，支持 WebGL 2 的 Chrome 或 Edge |
| 制作角色 | 推荐 Windows；Codex、Git、Python 3.10+、Node.js 22+、可用的 Codex CLI 图像生成与 Real-ESRGAN（Vulkan） |
| 导出直播包 | Python 3.10+；VTS 导出另需 NumPy、Pillow、Node.js 22+、支持 WebGL 2 的 Chrome 或 Edge。可在本地完成，无需安装 Cubism Editor |
| 自动验收 | 制作仓库和配套补丁、Node.js 22+、Chrome 或 Edge。使用本地回环地址 |

<details>
<summary><b>PowerShell：从零准备制作仓库</b></summary>

以下示例使用手动安装到个人目录的 Skill。请从一个路径只含英文字母、数字和常规分隔符的新工作区开始，若通过安装器安装，请将 `$S` 指向真实的技能目录。已有制作仓库时先核对版本和改动。

```powershell
$S = Join-Path $HOME '.agents\skills\live2dskill'
$env:KESHIN2D_WORK = Join-Path $PWD.Path 'keshin2d_work'
git clone https://github.com/rotejin/Keshin2D.git
if ($LASTEXITCODE -ne 0) { throw '请检查网络或现有目录' }
Set-Location .\Keshin2D
git switch -c codex/avatar ff2cfd99816e11b31e4f81f14c95241a310e6765
if ($LASTEXITCODE -ne 0) { throw '请核对上游提交' }

foreach ($file in 'keshin-zh.patch', 'keshin-studio.patch') {
    $patch = Join-Path $S "assets\$file"
    git -c core.autocrlf=false apply --check "$patch"
    if ($LASTEXITCODE -ne 0) { throw "检查版本或已应用的补丁：$file" }
    git -c core.autocrlf=false apply "$patch"
    if ($LASTEXITCODE -ne 0) { throw "应用失败：$file" }
}
```

以上两份补丁按顺序应用。已有旧版简中补丁的项目，先备份并确认版本，只应用 `keshin-studio.patch`。

准备项目虚拟环境。放大工具会额外下载约 50 MB，已有时可跳过对应命令。

```powershell
py -3 -m venv .venv
$PY = '.\.venv\Scripts\python.exe'
& $PY -I -m pip install -r tools\requirements.txt
& $PY -I -X utf8 partsgen\tools\pipeline.py install-upscaler
& $PY -I -X utf8 partsgen\tools\pipeline.py check
& $PY -I -X utf8 tools\serve.py
```

`KESHIN2D_WORK` 是工作稿目录，位于源码仓库外。新开 PowerShell 时重新设定相同路径。依赖和操作系统细节见 [上游 partsgen 指南](https://github.com/rotejin/Keshin2D/blob/ff2cfd99816e11b31e4f81f14c95241a310e6765/partsgen/README.md)。

</details>

<details>
<summary><b>PowerShell：预检素材、创建角色和跑验收</b></summary>

继续使用上面的变量，在 Keshin2D 源码根目录执行。将图片路径替换为你自己的静态 PNG。

```powershell
& $PY -I -X utf8 "$S\scripts\prepare.py" xia '..\素材\小夏\正面.png'
```

默认只打印计划。确认名称与路径后，追加 `--create` 会复制模板和原图、写入 8 个口型入口。同名角色将停止创建。后续绘图、拆件、绑定和模型导出由 Codex 按 [SKILL.md](skills/live2dskill/SKILL.md) 推进。

导出后，启动 `start_xia.bat`，在制作仓库根目录运行下列命令。将 `8770` 换成启动窗口中的端口，每次使用新的输出目录。

```powershell
node "$S\scripts\review.mjs" xia "$env:KESHIN2D_WORK\xia\review-01" 8770
```

验收先固定视线逐个切换预设，避免截到眨眼中间帧；随后重新打开正常页面测速。退出码：`0` 通过，`1` 运行或交互失败，`2` 帧率低于目标。查看 `report.json` 的 `fps`、`p95ms`、`over50ms`，并逐张检查截图。帧率取决于设备、窗口大小和角色复杂度。

</details>

<details>
<summary><b>PowerShell：把已有角色导出到 OBS 或 VTube Studio</b></summary>

在打好两份补丁的 Keshin2D 根目录执行，`xia` 对应 `models/xia/model.json`。输出目录须为仓库外的新目录。

```powershell
& $PY -I -B -X utf8 "$S\scripts\export_studio.py" xia '..\studio-xia-01' --target both
```

仅做 OBS 用 `--target obs`，仅做 VTube Studio 用 `--target vts`。可选 `--lang en` 切换 OBS 页面的初始语言，`--port 18771` 指定端口，`--name Xia_v2` 指定 VTS 目录名，`--notice '署名.txt'` 随包附上已核对的授权说明。见[导出与验收指南](skills/live2dskill/references/studio.md)。

</details>

<details>
<summary><b>常见问题</b></summary>

**为什么示例里是 26 个表情，MiMo 却有 34 组？**

上游「小水母」有 26 种基础表情。MiMo 在此基础上增加了 8 个独立口型，共 34 组。MiMo 面板上方常驻 8 个快捷表情，点「更多表情与口型（26）」会展开余下的 18 种表情和 8 个口型。括号里显示的是折叠起来的数量。

自制角色如果展开后仍缺口型，请检查 `char.json` 中的 `expr` 和嘴部关键图，再对照[预设清单](skills/live2dskill/assets/presets.json)重新导出。

**怎么切换界面语言？**

主面板与遥控器顶部有语言菜单，默认简体中文。也可在角色网址后加 `&lang=en`、`&lang=ja` 或 `&lang=zh-CN`。切换后页面会刷新，表情 ID、快捷键和遥控指令保持一致。缺少菜单时，检查第二份补丁和 `js/locale-en.js`。

**双击 HTML 后为什么是空白页？**

在 OBS 包里双击 `start.bat`，或在制作工程中双击 `start_xia.bat`（将 `xia` 换成角色 ID），保留终端窗口，打开它显示的本机网址。浏览器需支持 WebGL 2。

**自动验收找不到浏览器怎么办？**

将环境变量 `AVATAR_CHROME` 指向已安装的 Chrome 或 Edge 可执行文件，再运行验收。

</details>

## 致谢与许可

**live2dskill** 的原创代码、文档和封面采用 [MIT](LICENSE)。VTS 导出器根据[公开的 MOC3 格式资料](https://github.com/AyagamiDev/docs/blob/main/model/moc3_file_format.md)独立实现，属于非官方工具。发行包不含 Live2D Cubism Core、VTube Studio 或用户的角色模型。

**MiMo 演示**　角色设计与立绘 © [@甶丶](https://space.bilibili.com/4168597)（Pixiv 72492206）。[原始发布](https://www.bilibili.com/opus/1242097128919007239) · [科技版设定与立绘出处](https://github.com/fuzhu-ai-chan/ai-chan-designs/blob/8ab02ec9823d9da92b5616452c3e84d86f5aa8db/%E8%A7%92%E8%89%B2/mimo/%E8%AE%BE%E5%AE%9A.md) · [作者授权说明](https://github.com/fuzhu-ai-chan/ai-chan-designs/blob/8ab02ec9823d9da92b5616452c3e84d86f5aa8db/%E7%89%88%E6%9D%83%E4%B8%8E%E6%8E%88%E6%9D%83.md)

MiMo 兔娘是同人创作。演示将科技版全身立绘改为正面半身，借助图像生成补全遮挡，拆分部件、绑定眼口与摆动，并录制动画和表情图。网页动图经过缩放与降帧，MP4 保留 1080 × 1080、60 fps。三份 `docs/mimo-*` 演示文件均依 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans) 分享：请保留署名，仅作非商业使用，改编后以相同许可共享。品牌和标识权利归各自权利人。

**Keshin2D**　制作管线、查看器和「小水母」示例来自 ろてじん 的 [Keshin2D](https://github.com/rotejin/Keshin2D/tree/ff2cfd99816e11b31e4f81f14c95241a310e6765)。所含上游代码、补丁及小水母示例图保留 [MIT 许可与版权声明](skills/live2dskill/assets/Keshin2D.LICENSE)。自备角色图按原作者的授权范围使用。
