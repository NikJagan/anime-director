"""Ask one role a question through a signed-in Codex CLI. Uses that account's plan."""
import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile

import studio

ROOT = Path(__file__).resolve().parents[1]
TEAM = json.loads((ROOT / "team/roles.json").read_text(encoding="utf-8"))


def find():
    path = shutil.which("codex")
    if not path:
        raise ValueError("Codex CLI not found. Install it with: npm install -g @openai/codex, then run: codex login")
    return path


def run(prompt, folder, images=(), write=False, effort="medium", timeout=600):
    """Run Codex once and return its last message."""
    folder = Path(folder).resolve()
    images = [Path(item).resolve() for item in images]
    for item in images:
        if not item.is_file():
            raise ValueError(f"Missing picture: {item}")
    with tempfile.TemporaryDirectory() as temp:
        answer = Path(temp) / "answer.txt"
        command = [find(), "exec", "--skip-git-repo-check", "--ephemeral",
                   "-s", "workspace-write" if write else "read-only", "-c", f"model_reasoning_effort={effort}",
                   "-C", str(folder), "-o", str(answer)]
        for item in images:
            command += ["-i", str(item)]
        try:
            code, out, wrong = finish([*command, "-"], prompt, timeout)
        except subprocess.TimeoutExpired:
            raise ValueError(f"Codex did not finish in {timeout} s. Check what it left before trying again.") from None
        if code or not answer.is_file():
            tail = "\n".join((wrong or out or "").strip().splitlines()[-8:])
            raise ValueError("Codex stopped: " + tail)
        return answer.read_text(encoding="utf-8").strip()


def finish(command, text, timeout):
    """Run a command. When time is up, stop it with everything it started, so it can't keep using the plan."""
    own = {} if os.name == "nt" else {"start_new_session": True}
    job = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                           encoding="utf-8", errors="replace", **own)
    try:
        out, wrong = job.communicate(text, timeout)
    except BaseException:
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(job.pid)], capture_output=True)
        else:
            os.killpg(job.pid, signal.SIGKILL)
        job.communicate()
        raise
    return job.returncode, out, wrong


def brief(role, question):
    if role not in TEAM["roles"]:
        raise ValueError("Unknown role. Choose from " + ", ".join(TEAM["roles"]))
    return (f"You are the anime-{role}. {studio.instruct(role)}\n\n"
            f"The toolkit is at {ROOT.as_posix()}. Read its files when your brief names them. "
            f"The current folder holds the film material.\n\nASSIGNMENT\n{question}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=list(TEAM["roles"]))
    parser.add_argument("question", help="The assignment, or @file.txt")
    parser.add_argument("--film", default=".", help="Folder with the film material")
    parser.add_argument("--image", action="append", default=[], help="Picture to attach, in order. Repeat for more")
    parser.add_argument("--effort", default="medium", choices=["low", "medium", "high"])
    args = parser.parse_args()
    question = args.question
    if question.startswith("@"):
        question = Path(question[1:]).read_text(encoding="utf-8")
    print(run(brief(args.role, question), args.film, args.image, effort=args.effort))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
