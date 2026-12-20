<p align="center">
  <img src="docs/banner.svg" alt="live2dskill · 让一张立绘动起来 · Codex Skill for Keshin2D" width="100%">
</p>

<p align="center">
  <a href="#成品预览"><b>MiMo 演示</b></a> · <a href="#安装"><b>安装</b></a> · <a href="#第一次使用"><b>上手</b></a> · <a href="#换个角色"><b>换角色</b></a> · <a href="https://rotejin.github.io/Keshin2D/"><b>上游试玩 ↗</b></a>
</p>

把立绘交给 Codex，做成会转头、眨眼、对口型的 **2D 浏览器头像**。装好后只要一句话：

```text
按 $live2dskill 做，素材在：素材/小夏
```

**26 种表情 + 8 种口型** · 中文面板与遥控器 · 九方向截图 · 帧率报告

> **先确认成品格式**：输出为 [Keshin2D](https://github.com/rotejin/Keshin2D) 的 `model.json` 和分层透明 PNG，在浏览器里运行。需要 Live2D Cubism 的 `.cmo3`、`.moc3` 或 VTube Studio 可导入模型时，需另做绑定与导出。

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

从科技版立绘出发，重绘被遮挡的部分，拆出眉眼、嘴形和发束。转头时，兔耳与双马尾会跟着摆动，发夹也随发束移动。上面是浏览器里的实际演示，高清版保留了完整的 **960 帧**。

## 安装

**推荐：复制这段话发给 Codex。** 它会从本仓库安装技能子目录。

```text
请用 $skill-installer 从 GitHub 安装：
仓库：chensichen0813-glitch/live2dskill
路径：skills/live2dskill
```

在新对话里输入 `$live2dskill`，选择 **可动头像制作 · live2dskill**。找不到时，重启 Codex 再试。

<details>
<summary><b>手动安装</b> · 下载 ZIP，复制一个文件夹</summary>

1. 在本页点 **Code → Download ZIP**，完整解压。
2. 找到 [`skills/live2dskill/`](skills/live2dskill)，把里面带有 `SKILL.md` 的 **整个 live2dskill 文件夹** 复制到下表任选一个位置。已有同名目录时先备份自己的改动。
3. 检查最终路径。最常见的问题是多套了一层目录，或者只复制了 `SKILL.md`。

| 使用范围 | 最终应当看到的文件 |
| --- | --- |
| 当前用户的所有项目 | `~/.agents/skills/live2dskill/SKILL.md` |
| 仅当前项目 | `<项目根目录>/.agents/skills/live2dskill/SKILL.md` |

Windows 下 `~` 代表用户主目录。还应保留同级 `agents/`、`assets/`、`scripts/`。详见 [Codex 技能发现规则](https://learn.chatgpt.com/docs/build-skills)。

</details>

## 第一次使用

### 1. 先跑示例，不花出图额度

在 Codex 中打开一个独立工作区，发下面这句。已有 Keshin2D 制作工程时，直接打开包含它的工作区。

```text
用 $live2dskill 检查环境。
缺源码时克隆指定版本的 Keshin2D，
应用简中补丁并启动示例。先不传图或生成。
```

浏览器打开后，移动鼠标看角色转头，按 **3** 试试开怀，再按 **1** 回到自然表情。看到「鼠标」「摄像头」「自动演示」说明中文版已生效。

### 2. 放入自己的角色图

优先选正脸清楚、五官无遮挡、头发和配饰完整的图片。有多张图时，把同一套服装的正面图、侧面图和细节图放在一起。

```text
按 $live2dskill 做，素材在：素材/小夏
```

也可以直接给一张图，例如 `素材/小夏/正面.png`。中文路径可以用。相对路径从当前工作区算起。

> **生成前会确认用量。** 完整角色通常要生成约 **40–50 张**部件图和候选图，耗时数小时。绘图会把选定的参考图和中间图发送给 OpenAI，并消耗账号额度。可以先要求只检查素材。新一批角色单独确认授权。

### 3. 打开成品

完整解压运行包。在 Windows 上，假设角色 ID 为 `xia`，双击 **`start_xia.bat`**，保留启动窗口。使用完毕后按 `Ctrl+C` 停止本地服务。

| 想试什么 | 怎么操作 |
| --- | --- |
| 转头、眨眼 | 移动鼠标或点「自动演示」；点「鼠标」切回 |
| 换表情 | 按 `1`～`8` 快捷切换，展开「更多表情与口型」查看全部 |
| 试口型 | 点「口型演示」无声试播；需要跟随声音时勾选「麦克风口型同步」 |
| 调整构图 | 拖动画面、滚轮缩放，双击还原；按 `H` 隐藏或显示面板 |
| 放进 OBS | 点「复制 OBS 链接」，粘贴到浏览器源，保持本地服务运行 |

## 换个角色

每个角色独立保存。替换路径即可复用同一套流程，眼睛的位置、发束和配饰会按新图重新测量。

| 场景 | 可以直接这样说 |
| --- | --- |
| 先判断适不适合制作 | `用 $live2dskill 看看素材/阿澄，选出最合适的正面图。只检查，不上传、不生成。` |
| 让 Codex 代选造型 | `按 $live2dskill 做，素材在：素材/阿澄。用蓝色外套那套，基准图和发型由你选。` |
| 修改已有角色 | `用 $live2dskill 调整 xia 的刘海，向右转时别遮住眼睛。保留旧版，先别重新出图。` |
| 只做验收 | `用 $live2dskill 验收已有角色 xia，给我 34 组预设、九方向截图和帧率报告。` |

## 操作界面与交付文件

<p align="center">
  <img src="docs/viewer-zh.png" width="860" alt="中文面板实拍：小水母示例，左侧是操控、口型、表情和手势按钮">
  <br>
  <sub>实拍：简中补丁运行上游自带的「小水母」示例。角色与原作 © ろてじん · <a href="skills/live2dskill/assets/Keshin2D.LICENSE">MIT</a></sub>
</p>

上图用「小水母」展示中文操作面板。MiMo 的 8 个独立口型为 A / I / U / E / O、微张、圆唇、露齿。手势和 Q 版变身取决于具体模型。页首小向导是独立的 SVG 动画。

| 交付内容 | 用途 |
| --- | --- |
| `models/xia/model.json`、`parts/*.png` | 浏览器运行时加载的模型和透明部件 |
| `partsgen/chars/xia/char.json` 与工作稿 | 继续调整、补画和重新导出。工作稿请单独保留 |
| `expressions.json`、34 张预设图、9 张转头图 | 对照实际表情参数，检查眼口位置、发丝和饰品遮挡 |
| `report.json` 和原始采样 | 比较自动演示、鼠标跟随加口型的帧率与卡顿，目标为 60 fps |

## 环境与手动命令

| 阶段 | 需要准备 |
| --- | --- |
| 查看运行包 | Python 3.8+，支持 WebGL 2 的 Chrome 或 Edge |
| 制作角色 | 推荐 Windows；Codex、Git、Python 3.10+、Node.js 22+、可用的 Codex CLI 图像生成与 Real-ESRGAN（Vulkan） |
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

git -c core.autocrlf=false apply --check "$S\assets\keshin-zh.patch"
if ($LASTEXITCODE -ne 0) { throw '请核对上游版本和补丁是否已应用' }
git -c core.autocrlf=false apply "$S\assets\keshin-zh.patch"
```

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
<summary><b>常见问题</b></summary>

**为什么示例里是 26 个表情，MiMo 却有 34 组？**

上游「小水母」有 26 种基础表情。MiMo 在此基础上增加了 8 个独立口型，共 34 组。MiMo 面板上方常驻 8 个快捷表情，点「更多表情与口型（26）」会展开余下的 18 种表情和 8 个口型。括号里显示的是折叠起来的数量。

自制角色如果展开后仍缺口型，请检查 `char.json` 中的 `expr` 和嘴部关键图，再对照[预设清单](skills/live2dskill/assets/presets.json)重新导出。

**怎么切换到中文？**

「上游试玩」打开的是日文原版。本地制作版默认简体中文。如果仍显示日文，先移除网址中的 `lang=ja` 再刷新，并检查源码里是否已有 `js/locale.js`。

**双击 HTML 后为什么是空白页？**

请双击 `start_xia.bat`（将 `xia` 换成你的角色 ID），保留终端窗口，打开它显示的本机网址。浏览器需支持 WebGL 2。

**自动验收找不到浏览器怎么办？**

将环境变量 `AVATAR_CHROME` 指向已安装的 Chrome 或 Edge 可执行文件，再运行验收。

</details>

## 致谢与许可

**MiMo 演示**　角色设计与立绘 © [@甶丶](https://space.bilibili.com/4168597)（Pixiv 72492206）。[原始发布](https://www.bilibili.com/opus/1242097128919007239) · [科技版设定与立绘出处](https://github.com/fuzhu-ai-chan/ai-chan-designs/blob/8ab02ec9823d9da92b5616452c3e84d86f5aa8db/%E8%A7%92%E8%89%B2/mimo/%E8%AE%BE%E5%AE%9A.md) · [作者授权说明](https://github.com/fuzhu-ai-chan/ai-chan-designs/blob/8ab02ec9823d9da92b5616452c3e84d86f5aa8db/%E7%89%88%E6%9D%83%E4%B8%8E%E6%8E%88%E6%9D%83.md)

MiMo 兔娘是同人创作。演示将科技版全身立绘改为正面半身，借助图像生成补全遮挡，拆分部件、绑定眼口与摆动，并录制动画和表情图。网页动图经过缩放与降帧，MP4 保留 1080 × 1080、60 fps。三份 `docs/mimo-*` 演示文件均依 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans) 分享：请保留署名，仅作非商业使用，改编后以相同许可共享。品牌和标识权利归各自权利人。

**Keshin2D**　制作管线、查看器和「小水母」示例来自 ろてじん 的 [Keshin2D](https://github.com/rotejin/Keshin2D/tree/ff2cfd99816e11b31e4f81f14c95241a310e6765)。所含上游代码、补丁及小水母示例图保留 [MIT 许可与版权声明](skills/live2dskill/assets/Keshin2D.LICENSE)。自备角色图按原作者的授权范围使用。
