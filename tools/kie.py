"""Direct Kie submission and recovery for one reviewed Kling take."""
import argparse
import hashlib
import ipaddress
import json
import math
import os
from pathlib import Path
import re
import socket
import sys
import time
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, HTTPRedirectHandler, build_opener
import uuid

import film
import motion
import records
import spend
import studio

API = "https://api.kie.ai/api/v1/"
UPLOAD = "https://kieai.redpandaai.co/api/file-stream-upload"
REFERENCE = "kling-4.5-preview/reference-to-video"
FRAME = "kling-4.5-preview/image-to-video"
PRO = "kling-3.0/video"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def connect(req):
    return build_opener(NoRedirect()).open(req, timeout=120)


def request(endpoint, body=None, mime="application/json"):
    key = os.environ.get("KIE_API_KEY", "").strip()
    if not key:
        raise ValueError("Set KIE_API_KEY privately in the host environment. See docs/kie.md.")
    url = UPLOAD if endpoint == "upload" else API + endpoint
    try:
        req = Request(url, data=body, headers={"Authorization": "Bearer " + key, "Content-Type": mime})
        with connect(req) as response:
            result = json.loads(response.read(2_000_000))
    except (OSError, ValueError) as error:
        if why := records.no_way_out(error):
            raise ValueError(why) from None
        raise ValueError(f"Kie request failed (HTTP {getattr(error, 'code', 'unknown')}). Inspect the receipt.") from None
    if not isinstance(result, dict) or result.get("code") != 200 or result.get("data") is None:
        raise ValueError("Incomplete Kie response. Check account and receipt.")
    return result["data"]


def balance():
    value = request("chat/credit")
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError("Unrecognized Kie balance.")
    return value


def check_url(url):
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.username or parts.password or parts.port not in (443, None):
        raise ValueError("Unexpected media URL.")
    return url


def picture_size(data):
    """Width and height from the start of a PNG or JPEG."""
    if data.startswith(b"\x89PNG\r\n\x1a\n") and data[12:16] == b"IHDR" and len(data) >= 24:
        return int.from_bytes(data[16:20]), int.from_bytes(data[20:24])
    place = 2
    while data.startswith(b"\xff\xd8") and place + 9 <= len(data) and data[place] == 0xFF:
        kind = data[place + 1]
        if kind == 0xFF:
            place += 1
        elif kind == 1 or 0xD0 <= kind <= 0xD9:
            place += 2
        elif 0xC0 <= kind <= 0xCF and kind not in (0xC4, 0xC8, 0xCC):
            return int.from_bytes(data[place + 7:place + 9]), int.from_bytes(data[place + 5:place + 7])
        else:
            place += 2 + int.from_bytes(data[place + 2:place + 4])
    raise ValueError("A reference is damaged. Export it again as PNG or JPEG.")


def upload(data):
    name, boundary = uuid.uuid4().hex, uuid.uuid4().hex
    ext = "png" if data.startswith(b"\x89PNG") else "jpg"
    mime = "image/png" if ext == "png" else "image/jpeg"
    parts = []
    for field, value in (("uploadPath", "images/anime-director"), ("fileName", f"{name}.{ext}")):
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{field}"\r\n\r\n{value}\r\n'.encode())
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{name}.{ext}"\r\nContent-Type: {mime}\r\n\r\n'.encode())
    parts.extend((data, f"\r\n--{boundary}--\r\n".encode()))
    response = request("upload", b"".join(parts), "multipart/form-data; boundary=" + boundary)
    return check_url(response["downloadUrl"])


def payload(spec, prompt, images):
    model, seconds, ratio = spec["model"], spec["duration_seconds"], spec["aspect_ratio"]
    if spec["service"] != "kie" or spec["unit"] != "credits" or spec["quote"] <= 0:
        raise ValueError("Use service kie, unit credits and a verified positive total quote.")
    if spec["resolution"] != "1080p" or type(seconds) is not int or not 3 <= seconds <= 45:
        raise ValueError("Use 1080p and 3 to 45 whole seconds.")
    args = {"prompt": prompt, "duration": seconds}
    if model == PRO:
        if not 1 <= len(images) <= 2 or seconds > 15 or ratio not in ("16:9", "9:16", "1:1") or spec["audio"] not in ("on", "off"):
            raise ValueError("Kling 3 Pro takes one or two frames, 3-15 s, 16:9, 9:16 or 1:1 and audio on/off.")
        args.update(mode="pro", multi_shots=False, image_urls=images, duration=str(seconds),
                    sound=spec["audio"] == "on", aspect_ratio=ratio)
    elif model in (REFERENCE, FRAME):
        if spec["audio"] != "on":
            raise ValueError("Kling 4.5 includes sound. Use audio on and mute in post if desired.")
        args.update(draft=False, resolution="1080p")
        if model == FRAME:
            if len(images) not in (1, 2) or ratio != "source":
                raise ValueError("Image-to-video uses one or two frames and aspect_ratio source.")
            args["first_frame_url"] = images[0]
            if len(images) == 2:
                args["last_frame_url"] = images[1]
        else:
            if not 1 <= len(images) <= 9 or ratio not in ("16:9", "9:16", "1:1", "21:9", "4:3", "3:4"):
                raise ValueError("Check reference count and aspect ratio.")
            if set(re.findall(r"@image_\d+\b", prompt)) != {f"@image_{i+1}" for i in range(len(images))}:
                raise ValueError("Mention each image by its index, starting with @image_1.")
            args.update(image_urls=images, aspect_ratio=ratio)
    else:
        raise ValueError("Unsupported direct model. See docs/kie.md.")
    return {"model": model, "input": args}


def prepare(home, folder):
    spec, files, version = motion.package(home, folder)
    refs = files[2:-2]  # Exclude local timing and script evidence.
    if not 1 <= len(refs) <= 9:
        raise ValueError("Supply one to nine approved images.")
    for path in refs:
        if path.suffix.lower() not in (".jpg", ".jpeg", ".png") or path.stat().st_size > 30_000_000:
            raise ValueError("Use PNG or JPEG up to 30 MB each. Check model-specific limits.")
    snapshots = [file.read_bytes() for file in files]
    digest = hashlib.sha256(b"anime-director-v1\0")
    for content in snapshots:
        digest.update(hashlib.sha256(content).digest())
    if digest.hexdigest() != version or json.loads(snapshots[1]) != spec:
        raise ValueError("Inputs changed while preparing the submission.")
    images = snapshots[2:-2]
    if not all(data.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff")) for data in images):
        raise ValueError("A reference is not PNG or JPEG.")
    if spec["model"] in (REFERENCE, FRAME):
        for path, data in zip(refs, images):
            wide, high = picture_size(data)
            if min(wide, high) < 300 or not 2 / 5 <= wide / high <= 5 / 2:
                raise ValueError(f"{path.name} is {wide} by {high} pixels. Kling 4.5 takes 300 or more on each side "
                                 "and a shape between 2:5 and 5:2.")
    prompt = snapshots[0].decode("utf-8")
    preview = payload(spec, prompt, [str(path) for path in refs])
    print("Local preview", version, "\n", json.dumps(preview, indent=2, ensure_ascii=False))
    print("One run. Quoted credits:", spec["quote"], "No automatic retry. Verify current pricing.")
    return spec, files, version, prompt, images


def confirm(folder, spec, version, available):
    try:
        import tkinter as tk
        from tkinter import messagebox
    except ImportError:
        raise ValueError("Use terminal approval in docs/kie.md. Desktop dialog unavailable."
                         + (" Python from Homebrew gets it with: brew install python-tk" if sys.platform == "darwin" else "")) from None
    try:
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)  # On a Mac the question can open behind the app that asked.
        details = (f"Allow one upload and paid Kie generation?\n{folder}\n{version}\n"
                   f"{spec['model']} | {spec['duration_seconds']}s | 1080p | {spec['aspect_ratio']} | audio {spec['audio']}\n"
                   f"Approve up to {spec['quote']} credits? Balance {available}. No retry.\n"
                   "Confirm current pricing. The local check cannot cap provider billing.\n\n"
                   "The reviewed prompt and these images will leave this computer:\n" + "\n".join(spec["references"]))
        try:
            return messagebox.askyesno("Anime Director | Kie approval", details, default="no", parent=root)
        finally:
            root.destroy()
    except tk.TclError:
        raise ValueError("Desktop unavailable. Use terminal approval in docs/kie.md.") from None


def save(path, info):
    part = path.with_name("kie-receipt-" + uuid.uuid4().hex + ".part")
    with part.open("x", encoding="utf-8") as stream:
        json.dump(info, stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    records.patient(lambda: part.replace(path))


def submit(home, folder, expected, ask=False):
    receipt = folder / "handoff.json"
    with records.locked(receipt):
        if receipt.exists():
            raise ValueError("Take already reserved. Check handoff.json and use poll. Never submit twice.")
        spec, files, version, prompt, images = prepare(home, folder)
        if version != expected:
            raise ValueError("Changed version. Review the new preview.")
        if needs := motion.missing(folder, version):
            raise ValueError("Still needs " + ", ".join(needs))
        cost = spec["quote"]
        before = balance()
        if before < cost:
            raise ValueError("Insufficient credits. No files uploaded.")
        if ask:
            if not confirm(folder, spec, version, before):
                raise ValueError("Approval cancelled. Nothing uploaded.")
            spend.approve(files, "kie", cost, "credits", "Yes in Kie confirmation for " + version, expected=version)
        if motion.missing(folder, version) or motion.package(home, folder)[2] != version:
            raise ValueError("Review or input changed. Stop and recheck.")
        spend.use(files, "kie", cost, "credits", expected=version)
        info = dict(service="kie", version=version, model=spec["model"], at=spend.now(),
                    quote=cost, balance_before=before, status="uploading")
        save(receipt, info)
        urls = [upload(data) for data in images]
        body = json.dumps(payload(spec, prompt, urls)).encode("utf-8")
        info.update(status="submission uncertain")
        save(receipt, info)
        task = request("jobs/createTask", body)
        task_id = task.get("taskId") if isinstance(task, dict) else None
        if not isinstance(task_id, str) or not re.fullmatch(r"[\w-]{1,200}", task_id):
            raise ValueError("No valid task ID. Check Kie history. Never resubmit automatically.")
        info.update(status="submitted", taskId=task_id)
        print("Kie task", task_id, flush=True)
        save(receipt, info)


def download(folder, url):
    target = folder / "result.mp4"
    if target.exists():
        raise ValueError("Existing result.mp4 preserved. Check it before continuing.")
    host = urlsplit(check_url(url)).hostname
    if not all(ipaddress.ip_address(item[4][0]).is_global for item in socket.getaddrinfo(host, 443)):
        raise ValueError("Refused non-public media host.")
    part = folder / ("result-" + uuid.uuid4().hex + ".part")
    # The media request never carries the API key.
    with connect(Request(url)) as response, part.open("xb") as out:
        while block := response.read(1024 * 1024):
            if out.tell() == 0 and block[4:8] != b"ftyp":
                raise ValueError("Unexpected video container. Inspect the job in Kie.")
            out.write(block)
        if not out.tell() or int(response.headers.get("Content-Length", out.tell())) != out.tell():
            raise ValueError("Incomplete video download. Use poll again.")
    os.link(part, target)
    part.unlink()
    return studio.stamp([target])


def poll(folder):
    path = folder / "handoff.json"
    with records.locked(path):
        info = records.read(path, {})
        if info.get("service") != "kie" or not info.get("taskId"):
            raise ValueError("No recorded Kie task ID. Check Kie history before taking further action.")
        if info.get("status") in ("downloaded", "fail"):
            print("Recorded job status:", info["status"])
            return True
        data = request("jobs/recordInfo?" + urlencode({"taskId": info["taskId"]}))
        if data.get("taskId") != info["taskId"] or data.get("model", info["model"]) != info["model"]:
            raise ValueError("Returned job identity mismatch.")
        state = data["state"]
        if state not in ("waiting", "queuing", "generating", "success", "fail"):
            raise ValueError("Unknown provider status. Inspect the job before proceeding.")
        info.update(status=state, checked=spend.now())
        if type(data.get("creditsConsumed")) in (int, float):
            info["creditsConsumed"] = data["creditsConsumed"]
        save(path, info)
        print("Job", state, "Reported credits:", info.get("creditsConsumed", "unknown"), flush=True)
        if state == "success":
            results = json.loads(data["resultJson"])["resultUrls"]
            if len(results) != 1:
                raise ValueError("Expected a single video. Check the provider result.")
            info.update(output=download(folder, results[0]), status="downloaded")
            save(path, info)
            print("Saved result.mp4. Review with tools/motion.py status FOLDER --take result.mp4")
        return state in ("success", "fail")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--film")
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("balance")
    for name in ("preview", "submit", "poll"):
        cmd = actions.add_parser(name)
        cmd.add_argument("folder", type=Path)
        if name == "submit":
            cmd.add_argument("--version", required=True)
            cmd.add_argument("--ask", action="store_true", help="Ask the director in a local confirmation window")
        if name == "poll":
            cmd.add_argument("--wait", action="store_true", help="Watch the same task for up to ten minutes")
    args = parser.parse_args()
    if args.action == "balance":
        print("Kie credits:", balance())
        return
    home = film.current(args.film)
    folder = motion.local(home, args.folder)
    if args.action == "preview":
        prepare(home, folder)
    elif args.action == "submit":
        submit(home, folder, args.version, args.ask)
    else:
        for _ in range(60 if args.wait else 1):
            if poll(folder) or not args.wait:
                return
            time.sleep(10)
        print("Still waiting. Resume poll --wait on the same folder.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, KeyError, TypeError, AttributeError, IndexError, json.JSONDecodeError):
        sys.exit("Incomplete network, file or provider result. Inspect handoff.json and Kie history. Do not resubmit.")
    except ValueError as error:
        sys.exit(str(error))
