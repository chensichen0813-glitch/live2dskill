"""Create an isolated partsgen starting point. Default: plan only, no writes."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import sys

from PIL import Image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("character", help="new ASCII model ID")
    parser.add_argument("reference", type=Path, help="chosen PNG (not a folder)")
    parser.add_argument("--create", action="store_true", help="write the template and src.png")
    args = parser.parse_args()
    name = args.character
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name):
        parser.error("Choose an ASCII ID starting with a letter or number, then letters, numbers, _ or -.")
    if re.fullmatch(r"con|prn|aux|nul|com[1-9]|lpt[1-9]", name, re.I):
        parser.error("This ID is reserved by Windows.")
    repo = Path.cwd()
    template = repo / "partsgen" / "chars" / "_template"
    if not (template / "char.json").is_file() or not (repo / "partsgen/tools/pipeline.py").is_file():
        parser.error("Run from the Keshin2D source root, not a viewer-only ZIP.")
    if not os.environ.get("KESHIN2D_WORK"):
        parser.error("Set KESHIN2D_WORK to the ASCII work root used by partsgen.")
    work = Path(os.environ["KESHIN2D_WORK"]).resolve()
    if not str(work).isascii() or work.is_relative_to(repo.resolve()):
        parser.error("Use an ASCII work root outside the served repository.")
    char = template.parent / name
    stage = work / name
    for path in (char, stage, repo / "models" / name, repo / f"start_{name}.bat"):
        if path.exists() or path.is_symlink():
            parser.error(f"Already exists: {path}. Resume the existing task or choose a new ID.")
    src = args.reference.resolve()
    if not src.is_file():
        parser.error("Choose one reference image file.")
    with Image.open(src) as image:
        if image.format != "PNG" or getattr(image, "is_animated", False):
            parser.error("Provide a single still PNG. Prepare a separate copy for other formats.")
        width, height = image.size
        image.verify()

    roster = Path(__file__).resolve().parents[1] / "assets" / "presets.json"
    presets = json.loads(roster.read_text(encoding="utf-8"))
    config = json.loads((template / "char.json").read_text(encoding="utf-8"))
    # The 26 base expressions live in the engine; only the eight mouth buttons are extra.
    extra = {p["name"]: {"mouth": {p["key"]: 1}} for p in presets if p["group"] == "mouth"}
    expr = config.setdefault("expr", {})
    if expr.keys() & extra.keys():
        parser.error("The template already defines some mouth presets. Reconcile them before creating.")
    expr.update(extra)
    print(f"{name}: {width} x {height}, {len(presets) - len(extra)} expressions + {len(extra)} mouth poses")
    print(f"Config: {char}\nInput:  {stage / 'src.png'}")
    if not args.create:
        print("Plan only. No files written.")
        return

    # mkdir/copytree refuse to merge into a previous character, including after a partial run.
    stage.mkdir(parents=True)
    shutil.copyfile(src, stage / "src.png")
    shutil.copytree(template, char)
    (char / "char.json").write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n",
                                    encoding="utf-8", newline="\n")
    print("Prepared locally. Next: adapt the character prompts and verify the drawing budget.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
