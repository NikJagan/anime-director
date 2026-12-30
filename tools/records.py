"""Change a shared record safely when several agents or runs work at the same time."""
import contextlib
import json
import os
from pathlib import Path
import ssl
import sys
import time


def read(path, empty=None):
    path = Path(path)
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else empty


def patient(action):
    """Windows refuses for a moment when another program has the file open."""
    for wait in (.02, .05, .1, .2, .4, None):
        try:
            return action()
        except PermissionError:
            if wait is None:
                raise
            time.sleep(wait)


def no_way_out(error):
    """Why a web address didn't open, in plain words. Nothing was sent when this returns a sentence."""
    if isinstance(getattr(error, "reason", error), ssl.SSLCertVerificationError):
        return "This Python can't open a safe connection yet, so nothing was sent. " + (
            "Double-click Install Certificates in the Python folder under Applications, then try again."
            if sys.platform == "darwin" else "Check the date of this computer, or install Python again from python.org.")
    return None


@contextlib.contextmanager
def locked(path, wait=10):
    lock = Path(path).with_name(Path(path).name + ".lock")
    lock.parent.mkdir(parents=True, exist_ok=True)
    end = time.monotonic() + wait
    while True:
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
            break
        except (FileExistsError, PermissionError):
            # Never broken by force: two runs could both do that, and then both spend.
            if time.monotonic() > end:
                raise ValueError(f"{Path(path).name} is in use. If nothing else is running, delete {lock}") from None
            time.sleep(.02)
    try:
        yield
    finally:
        patient(lambda: lock.unlink(missing_ok=True))


@contextlib.contextmanager
def change(path, empty):
    """Read, change and save as one step. Nothing is saved when the change fails."""
    path = Path(path)
    with locked(path):
        data = read(path, empty)
        yield data
        part = path.with_name(path.name + ".part")
        part.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        patient(lambda: os.replace(part, path))
