<p align="center">
  <img src="docs/banner-en.svg" alt="live2dskill · From art to stream · A Codex skill for Keshin2D" width="100%">
</p>

<p align="center">
  <a href="README.md">简体中文</a> · <b>English</b>
  <br>
  <a href="#mimo-in-motion">Demo</a> · <a href="#install">Install</a> · <a href="#first-run">Quick start</a> · <a href="#obs-studio">OBS</a> · <a href="#vtube-studio">VTube Studio</a>
</p>

**Turn an illustration into a 2D VTuber for OBS or the Steam edition of VTube Studio.**

Codex separates the layers, rigs the face and checks head turns, blinks and lip sync. After installation, try:

```text
Use $live2dskill on art/Xia.
```

| Target | Output |
| --- | --- |
| [OBS Studio](#obs-studio) | A transparent browser source, a scene collection and a separate remote |
| [VTube Studio](#vtube-studio) | A runtime model with `.moc3`, `.model3.json`, textures, expressions and a sample motion |
| [Local edits](#files-and-controls) | A Keshin2D `model.json`, layered PNGs and editable build settings |

**26 expressions + 8 mouth shapes** · Nine viewing angles · Frame timing report<br>
UI: English / 简体中文 / 日本語

## MiMo in motion

<p align="center">
  <a href="docs/mimo-demo.webp"><img src="docs/mimo-demo.webp" width="400" alt="MiMo in her orange hoodie, holding a rabbit, tilting her head and changing expressions"></a>
  <br>
  <b>MiMo · Tech outfit</b> · 16 seconds, silent
  <br>
  <a href="https://github.com/chensichen0813-glitch/live2dskill/raw/refs/heads/main/docs/mimo-demo.mp4"><b>HD MP4 · 60 fps</b></a> · <a href="docs/mimo-expressions.png"><b>All 34 presets</b></a>
  <br>
  <sub>Character &amp; art: <a href="https://space.bilibili.com/4168597">@甶丶</a> · Noncommercial adaptation</sub>
  <br>
  <sub><a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a> · <a href="#credits-and-license">Source &amp; changes</a></sub>
</p>

This recording comes from the running Keshin2D character. MiMo uses **113 transparent PNG layers**. Watch the hairpin follow the fringe while her ears and twin tails sway. The MP4 preserves all 960 frames.

**Tested with the same character:** OBS Studio 33.0.3 showed the character over a light gray layer and responded to Hearts, Wink and the O mouth shape. VTube Studio 1.35.10 on Steam loaded the model, created 14 tracking mappings and played the `Hello` motion with the camera off.

## Install

**Paste this into Codex:**

```text
Install from GitHub via $skill-installer:
Repo: chensichen0813-glitch/live2dskill
Path: skills/live2dskill
```

Open a new chat and type `$live2dskill`. If it doesn't appear, restart Codex.

<details>
<summary><b>Manual install</b> · Download the ZIP and copy one folder</summary>

Choose **Code → Download ZIP**. Extract it, then copy the entire [skills/live2dskill](skills/live2dskill) directory, including `SKILL.md`, `agents/`, `assets/`, `references/` and `scripts/`. Back up any local changes first.

| Scope | File you should see |
| --- | --- |
| All your projects | `~/.agents/skills/live2dskill/SKILL.md` |
| Current project only | `<project>/.agents/skills/live2dskill/SKILL.md` |

On Windows, `~` is your home directory. See [Codex skill discovery](https://learn.chatgpt.com/docs/build-skills).

</details>

## First run

### 1. Try a sample before spending image credits

Open a dedicated workspace in Codex, or the workspace that already contains your Keshin2D project.

```text
Check setup with $live2dskill.
Clone the pinned Keshin2D if needed.
Apply both patches. Start in English.
No image uploads or generation.
```

Move the mouse, press **3** to laugh, then **1** for neutral. Use the menu at the top of the viewer or remote to switch languages. The [upstream demo](https://rotejin.github.io/Keshin2D/) runs in Japanese.

### 2. Add your own artwork

Choose a clear front view with the eyes, mouth, hair and accessories visible. Keep side views and detail shots of the same outfit together. You can give Codex a folder or a single image.

```text
Use $live2dskill on art/Xia/front.png.
Export for OBS and VTube Studio.
Use English.
```

**Budget:** a new character typically takes about 40–50 generated images and several hours. Codex asks before sending selected reference images and intermediate artwork to OpenAI and using your image quota. Exporting a finished character is local and does not require new image generation.

### 3. Open the character

For a character named `xia`, extract `xia-OBS.zip` and launch **`start.bat`** on Windows. In the production checkout, use `start_xia.bat`. Keep the terminal open; press `Ctrl+C` to stop the local server.

| Try | How |
| --- | --- |
| Turn and blink | Move the pointer or select **Auto demo**. Select **Mouse** to return. |
| Switch expressions | Use keys **1–8** or expand **More expressions & mouth shapes**. |
| Test speech | Select **Test lip sync** for a silent animation. Enable **Mic lip sync** to use your voice. |
| Reframe | Drag to move, scroll to zoom, double-click to reset. Press **H** to hide or show the panel. |

## OBS Studio

1. Extract **`xia-OBS.zip`**. On Windows, run **`Start-OBS.bat`** and leave the terminal open.
2. Add a [Browser Source](https://obsproject.com/kb/browser-source) to an existing OBS scene. Leave **Local file** off and paste the address from **`OBS-URL.txt`** into **URL**. Try 1080 × 1080 with a custom rate of 60 fps. Alternatively, import `OBS-Scene.json` as a separate scene collection.
3. Place the source above your game or slides. Open **`Controls.html`** separately and select **Wink** or **Hearts**. Only the character appears on stream.

If the port is busy, use the viewer and remote addresses printed in the terminal. Stop the server with `Ctrl+C` when you're done.

## VTube Studio

1. Open [VTube Studio on Steam](https://store.steampowered.com/app/1325860/VTube_Studio/). From the model picker, open the [Live2DModels folder](https://github.com/DenchiSoft/VTubeStudio/wiki/Loading-your-own-Models).
2. Extract **`xia-VTubeStudio.zip`**. Copy the complete `xia_Keshin2D` folder into `Live2DModels`, keeping the atlas, `expressions/` and `motions/` together. Use a new name for a revision to preserve existing hotkeys and settings.
3. Select the character and run **Auto-Setup**. If the picker says **No Icon**, open Model Settings, click the icon in the top right and choose `icon.png`.
4. **Try it without a camera.** Set the idle animation for lost tracking to `Hello` and choose a two-second delay. You can also assign **Play Animation** to `motions/Hello.motion3.json`. This six-second clip turns the head, blinks and moves the mouth.
5. Assign **Set/Unset Expression** hotkeys to files in `expressions/`. Face presets hold the eyes and brows; mouth presets override live lip sync. Clear expressions to restore tracking.

The exporter samples 27 head poses from a layered partsgen character with key eyes, a key mouth and all 34 presets. It rebuilds meshes, deformers and facial controls for playback. On full-neck rigs, the upper edge follows the jaw during wide turns while the collar stays attached to the body. The editable Cubism Editor project format (`.cmo3`) requires a separate authoring step. Character-specific gestures, video overlays and chibi transformations stay in Keshin2D.

## Reuse the workflow

| Goal | Tell Codex |
| --- | --- |
| Check the art | `Use $live2dskill to pick the best front view in art/Ari. Inspect only, no upload or generation.` |
| Choose an outfit | `Use $live2dskill on art/Ari. Use the blue jacket. Pick the base and hair for me.` |
| Fix an existing character | `Use $live2dskill to adjust Xia's bangs so they clear the eyes on right turns. Keep a backup. No new images.` |
| Export only | `Use $live2dskill to export xia for OBS and VTube Studio. Keep the source unchanged.` |
| Run checks | `Use $live2dskill to review xia: 34 presets, nine angles and frame timings.` |

## Files and controls

The GitHub ZIP contains the skill and previews. Your own character is built locally. Keep the two output archives separate from your source art, work files and QA reports.

| Path | Purpose |
| --- | --- |
| `xia-OBS.zip` | Local preview, transparent source, scene collection and remote |
| `xia-VTubeStudio.zip` | Runtime model, atlas, 34 expression files, model icon and test motion |
| `models/xia/model.json` and `models/xia/parts/*.png` | Model and textures. Move the entire character folder when switching Keshin2D projects. |
| `partsgen/chars/xia/char.json` and work files | Revise the artwork and rebuild the rig. |
| `expressions.json` and `report.json` | Preset values and frame timings. Check the 34 preset images and nine angle captures alongside them. |

<p align="center">
  <img src="docs/viewer-en.png" width="860" alt="Kurage in the English viewer with tracking, lip sync, expressions and gestures">
  <br>
  <sub>Kurage by ろてじん · <a href="skills/live2dskill/assets/Keshin2D.LICENSE">MIT</a> · <a href="docs/viewer-zh.png">Chinese controls</a></sub>
</p>

MiMo’s eight mouth shapes are A, I, U, E, O, Parted, Round and Teeth. The animated guide in the header is a separate SVG.

## Requirements and commands

| Task | Requirements |
| --- | --- |
| Run the local viewer | Python 3.8+ and Chrome or Edge with WebGL 2 |
| Create a character | Windows recommended; Codex, Git, Python 3.10+, Node.js 22+, Codex CLI image generation and Real-ESRGAN (Vulkan) |
| Export for OBS | Python 3.10+ and the patched Keshin2D source |
| Export for VTube Studio | Also NumPy, Pillow, Node.js 22+ and a WebGL 2 browser; Cubism Editor is not required |
| Automated review | Patched checkout, Node.js 22+, Chrome or Edge, a loopback address |

<details>
<summary><b>PowerShell: prepare a clean checkout</b></summary>

Start in a new workspace with an ASCII path. Point `$S` at your actual installation. These commands assume the manual user-level installation described above.

```powershell
$S = Join-Path $HOME '.agents\skills\live2dskill'
$env:KESHIN2D_WORK = Join-Path $PWD.Path 'keshin2d_work'
git clone https://github.com/rotejin/Keshin2D.git
if ($LASTEXITCODE -ne 0) { throw 'Check the network or existing directory' }
Set-Location .\Keshin2D
git switch -c codex/avatar ff2cfd99816e11b31e4f81f14c95241a310e6765
if ($LASTEXITCODE -ne 0) { throw 'Check the pinned revision' }

foreach ($file in 'keshin-zh.patch', 'keshin-studio.patch') {
    $patch = Join-Path $S "assets\$file"
    git -c core.autocrlf=false apply --check "$patch"
    if ($LASTEXITCODE -ne 0) { throw "Check the revision and existing patches: $file" }
    git -c core.autocrlf=false apply "$patch"
    if ($LASTEXITCODE -ne 0) { throw "Could not apply $file" }
}
```

If you have already applied the original Chinese patch, back up local changes and check only the second patch against that version. The optional upscaler download is about 50 MB; skip it if installed.

```powershell
py -3 -m venv .venv
$PY = '.\.venv\Scripts\python.exe'
& $PY -I -m pip install -r tools\requirements.txt
& $PY -I -X utf8 partsgen\tools\pipeline.py install-upscaler
& $PY -I -X utf8 partsgen\tools\pipeline.py check
& $PY -I -X utf8 tools\serve.py
```

Keep the work directory outside the repository. Restore the same `KESHIN2D_WORK` in new shells. See the [upstream partsgen instructions](https://github.com/rotejin/Keshin2D/blob/ff2cfd99816e11b31e4f81f14c95241a310e6765/partsgen/README.md).

</details>

<details>
<summary><b>PowerShell: inspect, create and review</b></summary>

From the patched checkout, with the variables above:

```powershell
& $PY -I -X utf8 "$S\scripts\prepare.py" xia '..\art\Xia\front.png'
```

This prints the plan. Append `--create` to initialize a new character and its mouth presets. Follow [SKILL.md](skills/live2dskill/SKILL.md) for generation, layering, rigging and export. Once the character is built, start `start_xia.bat`. In a second terminal, set the paths and use the port printed by the launcher:

```powershell
node "$S\scripts\review.mjs" xia "$env:KESHIN2D_WORK\xia\review-01" 8770
```

Use a new output directory for each review. After the pose checks, the tool reloads live tracking and measures both demo and mouse + lip sync. Exit codes: **0** passed, **1** runtime or interaction failure, **2** below 60 fps. Inspect `fps`, `p95ms` and `over50ms` alongside the screenshots. Results depend on hardware, resolution and rig complexity.

</details>

<details>
<summary><b>PowerShell: export an existing character</b></summary>

Use a new output directory outside the repository. Run this from the patched Keshin2D project:

```powershell
& $PY -I -B -X utf8 "$S\scripts\export_studio.py" xia '..\studio-xia-01' --target both --lang en
```

Use `--target obs` or `--target vts` for a single format, `--port 18771` for a different OBS port, `--name Xia_v2` for a new VTS folder, or repeat `--notice credits.txt` to include approved artwork credits and license text. More details in the [export guide](skills/live2dskill/references/studio.md).

</details>

<details>
<summary><b>FAQ</b></summary>

**Why 26 expressions here and 34 presets in the demo?** Kurage has 26 expressions. A complete new character adds eight mouth shapes. Eight favorites stay visible, so the “more” count of 26 represents the other 18 expressions and eight mouth shapes. For missing controls, check the [preset list](skills/live2dskill/assets/presets.json), `char.json` and mouth key art.

**How do I switch languages?** Choose **English**, **简中** or **日本語** in the viewer or remote. You can also append `&lang=en`, `&lang=zh-CN` or `&lang=ja` to a model URL. Without the menu, check the second patch and `js/locale-en.js`.

**Why does opening index.html show a blank page?** Run the launcher instead. Keep the server running and use the local URL in a WebGL 2 browser.

**Browser not found?** Set `AVATAR_CHROME` to your Chrome or Edge executable.

</details>

## Credits and license

Original live2dskill code, documentation and banners use the [MIT License](LICENSE). This unofficial VTS exporter implements the [documented MOC3 layout](https://github.com/AyagamiDev/docs/blob/main/model/moc3_file_format.md). No Live2D Cubism Core library, VTube Studio application or private character model is distributed here.

**MiMo demo.** Character design and illustration © [@甶丶](https://space.bilibili.com/4168597) (Pixiv 72492206). [Original post](https://www.bilibili.com/opus/1242097128919007239) · [Character sheet](https://github.com/fuzhu-ai-chan/ai-chan-designs/blob/8ab02ec9823d9da92b5616452c3e84d86f5aa8db/%E8%A7%92%E8%89%B2/mimo/%E8%AE%BE%E5%AE%9A.md) · [Artist’s permission and terms](https://github.com/fuzhu-ai-chan/ai-chan-designs/blob/8ab02ec9823d9da92b5616452c3e84d86f5aa8db/%E7%89%88%E6%9D%83%E4%B8%8E%E6%8E%88%E6%9D%83.md)

MiMo is a fan design. The tech outfit was adapted into a front-facing bust, with image generation to complete occluded areas. The rig separates layers for facial poses and secondary motion. The WebP is resized and frame-reduced; the MP4 is 1080 × 1080 at 60 fps. All three `docs/mimo-*` previews are [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/): give credit, use noncommercially and share adaptations under the same terms. Brand names and marks belong to their respective owners.

**Keshin2D.** The pipeline, viewer and Kurage sample come from [Keshin2D by ろてじん](https://github.com/rotejin/Keshin2D/tree/ff2cfd99816e11b31e4f81f14c95241a310e6765). Upstream code, patches and Kurage screenshots retain the [original MIT notice](skills/live2dskill/assets/Keshin2D.LICENSE). Use your own artwork within its license.
