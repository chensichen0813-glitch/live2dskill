# 从已有角色导出直播包

在**可信的 Keshin2D 源码根目录**执行。先核对 `models/<id>/model.json`、透明部件、角色授权以及两份补丁。运行包里只有播放文件时，先在匹配的制作仓库副本中放入该模型目录。使用相同版本的 `js/` 和 `partsgen/tools/chromeclose.mjs`。不要从陌生模型包直接执行启动器或 JS。

```powershell
$S = Join-Path $HOME '.agents\skills\live2dskill'
$PY = '.\.venv\Scripts\python.exe'
& $PY -I -B -X utf8 "$S\scripts\export_studio.py" xia '..\studio-xia-01' --target both
```

`--target obs` 只打包运行所需的网页、模型和依赖，Python 3.10+ 标准库即可制包。选 `vts` 或 `both` 另需制作环境的 NumPy、Pillow、Node.js 22+ 和支持 WebGL 2 的本机浏览器；可用 `AVATAR_CHROME` 指定可执行文件。VTS 导出和截图任务串行，必要时设纯 ASCII 的 `KESHIN2D_WORK`。在 Windows 上也把本次会话的 `TEMP`、`TMP` 指到一个已经创建的纯 ASCII 临时目录，再跑仓库检查。保留程序输出的真实错误。

`--notice '署名.md' --notice '许可.txt'` 将**明确选定的**文本随包附上。先检查作者、来源、改动、许可和文本中的相对链接，避免暴露私人目录。独立输出路径须为未使用的目录，保留原模型和旧包。部分目标失败时，保留已完成的 ZIP，修正原因后只对失败目标用新的输出路径重试。可从 `export.json` 查看成功的整次导出。

## 检查头颈衔接

在固定九方向以外，还要同时转头、抬下巴、向反方向歪头，特别检查耳后和下颌两侧。两种直播导出会给完整颈部启用 `neckJoin=1`：只将颈部上沿向下颌后方延伸，衣领与下半段继续跟随身体。把 `bodyTwist.neckJoin` 写入制作输入 `char.json` 可固定选择；默认对短颈启用，原画已自行处理时可显式设为 `false`。在 VTube Studio 试播完整的 Hello 动作，尤其是第 1.3 和 4.1 秒。若发现切口、肤色断层或网格交叉，修正源图或绑定后重新导出，保留用户的追踪设置。

## OBS Studio

1. 解压 `xia-OBS.zip`。在 Windows 下，`start.bat` 打开独立预览；`Start-OBS.bat` 只启动本机服务，默认 127.0.0.1:18770。二选一。其他系统用包内 `START-HERE.txt` 的 Python 命令。可用 `--port 18771` 改导出端口，`--lang en` 改角色与遥控器的初始语言。
2. 在隔离场景中添加 [Browser Source](https://obsproject.com/kb/browser-source)，使用 `OBS-URL.txt` 的 URL，关闭“本地文件”，1080×1080、60 fps。也可导入 `OBS-Scene.json` 为独立场景集合，保留原集合。若启动窗口显示的实际端口不同，以打印的两个 URL 为准，更新来源和遥控页，或指定空闲端口重新导出。
3. `Controls.html` 在另一窗口打开遥控器。确认 `ui=0&bg=transparent&cue=1` 生效，放一层临时纯色在角色**下方**，看头发和衣服边缘；点眨眼、O 口型、自然，核对实际画面以及接收数。切语言后再发一条。移走临时测试层。未获 OBS 实测权限时只验回环页和遥控器。OBS 状态栏显示场景帧率，网页的实测帧间隔见 `review.mjs`。
4. 想随人脸开口时，按用户选择走 VTS 真人跟踪或在获准的普通浏览器里开摄像头及麦克风。OBS 浏览器源的权限、校准和存储独立。不要默认启用设备。

## VTube Studio（Steam）

- 目标是标准 partsgen 分层角色，具备左右关键眼形、关键嘴形及 34 个可用预设。只使用模型当前出图；无需重画。替换整张脸的特殊模型、独立手势、演出视频、Q 版和 DFPM 不在此管线内。缺少控制层时说明缺项；继续可独立制作的 OBS 包。
- `sample.mjs` 用隔离的本机无界面渲染器采样，不改原工程。`rigging.py` 与 `moc3.py` 写出独立的三角网格、变形器和眼口参数。仅导出运行模型；此流程不生成 Cubism Editor 的 `.cmo3`。不捆绑或下载 Cubism SDK。建议按 [官方说明](https://www.live2d.com/en/cubism/download/moc3/) 用已获许可的官方工具检查新模型，未通过就修复导出器后重验。
- 检查 `xia-VTubeStudio.zip`：解压后直接得到一个角色文件夹，`.model3.json` 引用的 `.moc3`、所有图集、物理（如有）、动作和 34 份 `.exp3.json` 要在包内，路径大小写正确。不要把贴图拆开。新名字用 `--name Xia_v2`。已存在同名文件夹时保留用户的 `.vtube.json`、热键和原设置。
- 获准后从 [模型选择菜单](https://github.com/DenchiSoft/VTubeStudio/wiki/Loading-your-own-Models) 打开 `Live2DModels`，放入整个角色文件夹。Windows 默认位置是 Steam 的 `steamapps/common/VTube Studio/VTube Studio_Data/StreamingAssets/Live2DModels`。选模型，执行 Auto-Setup。首次显示 No Icon 时在模型设置选取 `icon.png`。可在「选择待机动画（当失去捕捉时）」选 `Hello` 及 2 秒延迟，也可用 `Play Animation` 预览 `motions/Hello.motion3.json`（6 秒、无声），检查左右转头、眨眼和嘴形，不需真实设备。用 [Set/Unset Expression](https://github.com/DenchiSoft/VTubeStudio/wiki/Expressions-%28a.k.a.-Stickers-or-Emotes%29) 试表情和元音，清空后回到实时追踪。固定表情会接管眉眼，口型预设会接管嘴形。
- 检查角色首帧、极限角、耳朵与饰品根部、瞳孔遮罩、口型和头发摆动。真正的面捕、麦克风及摄像头要有独立授权。保留实际回执：写出文件、官方运行库载入、VTS 客户端加载、实际动作以及真人跟踪分开记录。
