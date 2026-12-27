"""Turn a scene file into a 3D blockout page you can open in any browser, and save its camera angles as pictures."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent / "blockout"
CDN = "https://cdn.jsdelivr.net/npm/three@0.160.1/build/three.min.js"
SET = {"box", "ground", "hills", "palm", "tree"}
EFFECTS = {"shadowblade", "crescent", "wave", "ring", "mask", "cloth", "ash", "splash"}
GEAR = {None, "sword", "knife", "trident", "staff"}


def triple(value, where):
    if not (isinstance(value, list) and len(value) == 3
            and all(isinstance(item, (int, float)) and math.isfinite(item) for item in value)):
        raise ValueError(f"{where} needs three numbers: left-right, up, front-back")


def check(scene):
    """Report mistakes in plain words before anything is built."""
    for key in ("title", "people", "set", "beats"):
        if not scene.get(key):
            raise ValueError(f"The scene file needs '{key}'")
    people = set(scene["people"])
    for item in scene["set"]:
        if item.get("type") not in SET:
            raise ValueError(f"Unknown set piece {item.get('type')}. Choose from " + ", ".join(sorted(SET)))
        if item["type"] != "hills":
            triple(item.get("at"), f"The {item['type']} in 'set', at")
        if item["type"] == "box":
            triple(item.get("size"), "The box in 'set', size")
        if item["type"] == "ground" and not (isinstance(item.get("size"), list) and len(item["size"]) == 2):
            raise ValueError("The ground in 'set' needs a size of two numbers: width and depth")
    for number, beat in enumerate(scene["beats"], 1):
        name = f"Beat {number} ({beat.get('name', 'no name')})"
        if not beat.get("name") or not beat.get("cameras"):
            raise ValueError(f"{name} needs a name and at least one camera")
        if beat.get("seconds", 2) <= 0:
            raise ValueError(f"{name} needs a length above zero")
        for who, pose in beat.get("people", {}).items():
            if who not in people:
                raise ValueError(f"{name} uses {who}, who is not in 'people'")
            if pose.get("weapon") not in GEAR:
                raise ValueError(f"{name}: unknown weapon {pose['weapon']}")
            for key in ("at", "hips", "rh", "lh", "rf", "lf", "dir", "aim"):
                if key in pose:
                    triple(pose[key], f"{name}, {who}, {key}")
        state = beat.get("state", {})
        if not isinstance(state, dict) or not all(isinstance(value, str) for value in state.values()):
            raise ValueError(f'{name}: state needs a name and a text for each thing, such as {{"Her sleeve": "torn"}}')
        for effect in beat.get("fx", []):
            if effect.get("type") not in EFFECTS:
                raise ValueError(f"{name}: unknown effect {effect.get('type')}")
        if sum(bool(camera.get("pick")) for camera in beat["cameras"]) > 1:
            raise ValueError(f"{name} has more than one pick")
        for camera in beat["cameras"]:
            where = f"{name}, camera {camera.get('name', 'no name')}"
            if not camera.get("name"):
                raise ValueError(f"{where} needs a name")
            owner = camera.get("eyes") or camera.get("over")
            if owner:
                if owner not in people:
                    raise ValueError(f"{where} follows {owner}, who is not in 'people'")
                if camera.get("over") and (len(people) < 2 or camera.get("on") and camera["on"] not in people):
                    raise ValueError(f"{where} looks over a shoulder, so it needs a second person from 'people' to look at")
            else:
                triple(camera.get("at"), where + ", at")
                triple(camera.get("look"), where + ", look")
    return scene


def load(path):
    try:
        return check(json.loads(Path(path).read_text(encoding="utf-8")))
    except json.JSONDecodeError as error:
        raise ValueError(f"The scene file is not valid JSON at line {error.lineno}: {error.msg}") from None


def build(scene, hosted=False):
    """Return one page. The normal page works offline. A hosted page loads the 3D library from a public address."""
    page = (HERE / "viewer.html").read_text(encoding="utf-8")
    library = (f'<script src="{CDN}"></script>' if hosted
               else "<script>" + (HERE / "vendor/three.min.js").read_text(encoding="utf-8").replace("</script", "<\\/script") + "</script>")
    data = json.dumps(scene, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return page.replace("<!--LIB-->", library).replace("/*SCENE*/null", data)


def browser():
    choices = [os.environ.get("CHROME_PATH"), *(shutil.which(name) for name in ("google-chrome", "chromium", "chrome", "msedge")),
               r"C:\Program Files\Google\Chrome\Application\chrome.exe",
               r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
               "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
               "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    if os.environ.get("LOCALAPPDATA"):
        choices.append(os.path.join(os.environ["LOCALAPPDATA"], r"Google\Chrome\Application\chrome.exe"))
    for item in choices:
        if item and Path(item).is_file():
            return item
    raise ValueError("Saving pictures needs Chrome or Edge. Set CHROME_PATH if it is installed somewhere else.")


def pictures(scene, folder, beat=None, progress=1.0, width=1280, every=False, grid=False):
    """Save every camera of one beat, or the picked camera of every beat, as a clean 16:9 picture."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    jobs = []
    for number, item in enumerate(scene["beats"]):
        if beat is not None and number != beat - 1:
            continue
        cameras = range(len(item["cameras"]))
        if beat is None and not every:
            cameras = [next((n for n in cameras if item["cameras"][n].get("pick")), 0)]
        jobs += [(number, camera) for camera in cameras]
    if not jobs:
        raise ValueError(f"There is no beat {beat}")
    program, height = browser(), width * 9 // 16
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        def save(job):
            number, camera = job
            only = (f"<style>#stage{{position:fixed!important;inset:0 auto auto 0;width:{width}px!important;height:{height}px!important;max-height:none!important}}</style>"
                    f"<script>addEventListener('load',()=>{{blockout.show({number},{camera},{progress},{str(grid).lower()});blockout.save()}})</script></body>")
            page = Path(temp) / f"{number}-{camera}.html"
            page.write_text(build(scene).replace("</body>", only), encoding="utf-8")
            done = subprocess.run([program, "--headless=new", "--no-first-run", "--enable-unsafe-swiftshader", "--force-device-scale-factor=1",
                                   f"--user-data-dir={temp}/profile-{number}-{camera}", f"--window-size={width + 100},{height + 300}",
                                   "--virtual-time-budget=2500", "--dump-dom", page.as_uri()],
                                  capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
            found = re.search(r'data-picture="data:image/png;base64,([^"]+)"', done.stdout)
            if not found:
                raise ValueError("The browser drew no picture. " + (done.stderr or "")[-300:])
            target = (folder / f"{number + 1:02}-{camera + 1}.png").resolve()
            target.write_bytes(base64.b64decode(found[1]))
            return target
        # Four browsers at once is quick without swamping a laptop.
        with ThreadPoolExecutor(max_workers=4) as pool:
            return list(pool.map(save, jobs))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_subparsers(dest="command", required=True)
    item = command.add_parser("build", help="Make the page")
    item.add_argument("scene")
    item.add_argument("output")
    item.add_argument("--hosted", action="store_true", help="Smaller page for a website. Needs internet to open")
    item = command.add_parser("pictures", help="Save camera angles as pictures. Uses Chrome or Edge")
    item.add_argument("scene")
    item.add_argument("folder")
    item.add_argument("--beat", type=int, help="Save every camera of this beat. Without it, saves the pick of each beat")
    item.add_argument("--every", action="store_true", help="Save every camera of every beat")
    item.add_argument("--width", type=int, default=1280)
    item.add_argument("--grid", action="store_true", help="Draw one-metre squares and the horizon, as a guide for whoever draws over it")
    item.add_argument("--progress", type=float, default=1.0, help="How far through the beat, 0 to 1")
    command.add_parser("check", help="Look for mistakes in a scene file").add_argument("scene")
    args = parser.parse_args()
    scene = load(args.scene)
    if args.command == "build":
        Path(args.output).write_text(build(scene, args.hosted), encoding="utf-8", newline="\n")
        print(args.output)
    elif args.command == "pictures":
        for path in pictures(scene, args.folder, args.beat, args.progress, args.width, args.every, args.grid):
            print(path)
    else:
        print(f"{len(scene['beats'])} beats, {sum(len(beat['cameras']) for beat in scene['beats'])} cameras, "
              f"{sum(beat.get('seconds', 2) for beat in scene['beats']):.1f} seconds")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        sys.exit(str(error))
