---
name: live2dskill
description: 把二次元设定图做成可动 2D 虚拟形象，或把已有 Keshin2D 角色导出到 OBS 和 Steam 版 VTube Studio（.moc3 / .model3.json）。支持简中、English、日本語界面及 26 种表情、8 种口型、九方向和帧率验收。Use live2dskill to rig character art, export a transparent OBS source or a VTube Studio runtime model, or check an existing avatar.
---

# 从设定图做可动头像

提供一张图或一个文件夹即可，例如 `按 $live2dskill 做，素材在：角色/小夏`。新角色默认保留 Keshin2D 分层 PNG、模型、制作参数、34 组预设与验收结果，分别交付 OBS 运行包和 VTube Studio 运行模型。界面默认简中，可切换到 English 和日本語。用户只要某种格式时只做该项；沿用现有角色的导出任务直接走下方「直播导出」，无需新画图。Cubism 可编辑工程 `.cmo3` 和 3D 投影另行安排。只问用法、评审或验收时按指定范围处理。

## 开始

1. 找当前项目或工作区下的 `Keshin2D` 源码，核对已有修改、角色目录和任务检查点。缺源码时按权限准备 [上游](https://github.com/rotejin/Keshin2D/tree/ff2cfd99816e11b31e4f81f14c95241a310e6765)，用独立目录，不覆盖旧版本。先读工作区约定、库根 `AGENTS.md`、`partsgen/README.md` 和 `MASTER_PROMPT.md`；制作前通读 `partsgen/WORKFLOW.md`、`KNOWHOW.md` 及指定样例复盘。先启动自带角色，实际操作、截图，再做新角色。
2. 只查看给定范围的参考图。优先脸部清楚、头发配饰完整的正面图，其他图用于核对左右、遮挡和颜色。多套服装不要混搭。保留原图、出处和许可；可自行决定的细节少打扰用户。新角色从素材推导唯一英文 ID，例如 `xia`。改旧角色则先看其 `char.json`、工作稿和输出，跳过新建。
3. 下面命令在源码根执行；`S` 为当前 Skill 目录，`PY` 代表项目虚拟环境的 Python 加 `-I -X utf8`。工作根 `KESHIN2D_WORK` 用仓库外可写的纯 ASCII 路径。优先沿用工作区已有的 `../.qa/keshin2d_work`（转为绝对路径）。运行 `PY partsgen/tools/pipeline.py check`；缺依赖先按权限处理。Windows 下非 ASCII 用户目录若妨碍检查，可仅为本次命令指定工作根下的 ASCII 临时目录。
4. 在指定版本的独立 Git 仓库根目录按顺序应用 `S/assets/keshin-zh.patch`、`S/assets/keshin-studio.patch`。每份分别先 `git -c core.autocrlf=false apply --check "补丁路径"`，成功后去掉 `--check` 再执行。已有简中版（`js/locale.js` 和 `window.__preset`）先核对改动，通常只需第二份。已含 `js/locale-en.js`、主面板和遥控器的 `#language` 及 `js/avatar.js` 的 `NECK_JOIN` 时核对实际页面，跳过已生效的补丁。ZIP 源码先确认未误用外层仓库；版本差异在独立副本中处理。保留原来的角色 ID、表情 ID、遥控指令和保存值。改公共代码按仓库要求回归。

## 制作和额度

- 选定一张静态 PNG。其他格式先在授权范围内准备 PNG 副本。运行 `PY "S/scripts/prepare.py" xia "图片路径"` 查看计划；确认是新角色后追加 `--create`。脚本仅复制原图到工作目录的 `src.png`、复制 `_template` 并给 `expr` 增加 8 组口型。不要先对新 ID 运行会建工作目录的 `pipeline.py status`。复用旧角色时避免覆盖其已有 `expr`。
- 生成前说明将送往何处的参考图和中间图、预计张数和时间、用量上限。典型完整制作约 40–50 张、数小时，按实际角色修正。**本次委托**尚未授权传图、使用对应绘图入口和额度时，合成一次简短确认。上次批次的授权不继承。可同时请用户决定是否委托你代选基准图、发型和试玩结果；已明确委托时自行挑选、留图并继续，否则在仓库指定节点展示并等用户选择。
- 按流程使用经批准的绘图入口；记录每张图、返工和备选的消耗。超时先核对原任务和已有输出，避免重发。额度不足、入口变更或换服务先停在相应节点并说明。同一角色只维护一份进度与素材账本。
- 依次处理基准图、无发底图、前后发束、脸部五官、身体、遮挡补全和饰品，按参考图重新测定锚点、眼睑、口型、遮罩、色调和摆动。遵守库规 `lashOver: 0`，睫毛放在头发下。外眼角被遮时先微调 `hair.front.adjust`，再看正面和左右侧脸。复用流程和命名，不搬其他角色的像素、几何或色值。完整颈部的角色应把 `bodyTwist.neckJoin` 设为 `true`，在抬头同时左右转脸、歪头，确认下巴遮住颈部上沿、衣领保持贴合。用 `PY partsgen/tools/pipeline.py model xia` 导出，只改生成输入，保留旧版；`models/` 和 `vendor/` 不手改。
- [预设清单](assets/presets.json) 中的 `name` 是引擎 ID，`label` 是简中显示，`id` 用于对接和截图。引擎提供含自然在内的 26 种基础表情；补齐所需的差分层和口型关键图，再接 A/I/U/E/O、微张、圆唇、露齿。缺项查差分、关键图和实际可见按钮，不用重命名同一张图凑数。

## 直播导出

- 从装有以上补丁的 Keshin2D 根目录运行 `PY "S/scripts/export_studio.py" xia "全新输出目录" --target both`。输出目录放源码仓库外。仅 OBS 用 `--target obs`，仅 VTube Studio 用 `--target vts`。指定英语界面时加 `--lang en`，日语用 `--lang ja`。对既有模型先核实用户给的 `models/xia/model.json` 及其 `parts/`，仅导出时跳过绘图、额度与放大器检查。
- 先看 [直播导出和验收](references/studio.md) 中对应的目标。OBS 走透明浏览器源和本机遥控器；VTS 目标为可加载的参数化模型文件夹，沿用 3×3×3 个采样姿态、表情与嘴形。使用已检查的角色署名与许可文本，`--notice` 可重复。按角色核实分享权利，代码许可见 [MIT](assets/live2dskill.LICENSE) 和 [上游声明](assets/Keshin2D.LICENSE)。
- 安装程序、接受协议、把文件放入用户的 Steam 库、写入现有 OBS 配置、启用真实摄像头或麦克风都需相应授权。仅获导出授权就把包放在本地，提供导入步骤。不启动直播、录屏、虚拟摄像头或付费服务。导出完成、运行库通过、客户端实测和真人追踪分别报告。

## 实测和交接

1. 每次有效修改后，用 `PY tools/serve.py --model xia --no-browser` 的实际回环地址打开页面或刷新，截图并看结果。用隔离浏览器，所有截图工具串行。按仓库检查九方向、全表情、眼口及饰品根部放大、实时眨眼、转头、口型过渡和摇摆。效果不好就改源配置后复测。
2. 在角色服务运行时执行 `node "S/scripts/review.mjs" xia "新输出目录" 8770`（换成实际端口）。脚本读取实际运行的表情参数并保存 34 张预设截图、九方向定格图、`expressions.json` 和 `report.json`；检查中文、选中状态、8 种口型权重、实际转头响应和运动中的帧间隔。退出码 1 表示运行或交互失败，2 表示测得低于目标。逐张看图，重点看斜转时五官漂移、闭眼漏色和唇线重叠。目标 60 fps；记录分辨率、模式、平均帧率、P95 帧间隔和卡顿。低于目标时保留失败数据，同场景定位瓶颈，调优后重测。用户另有验收要求则追加。
3. 按库规跑 `PY tools/check_repo.py` 和 `node partsgen/tools/uicheck.mjs 角色ID 输出目录`；公共查看器还需测 kurage02、chiwa，动作变更做原姿态对照。用 `AVATAR_CHROME` 指定本机的 Chrome 或 Edge。补丁已处理 Windows Edge 二次启动，`uicheck` 使用模拟摄像头，实机验收另标。查 `partsgen/tools/procs.ps1`，仅结束自己启动的测试进程。
4. 复制本轮验过的预设清单到角色目录，记录控制、来源、许可、耗用、工程和测试证据。对每个所需目标检查 ZIP 内容和模型引用，从解压版验证。保留启动脚本、说明、署名与许可。保留本地制作工程，勿捎带无关角色、私人素材、工作日志或凭据。给出打开位置、最简玩法、实测值和遗留问题。上传、推送和发布另行授权。
