"""Local labeling with Qwen3-VL and a loopback llama.cpp server."""

import base64
import hashlib
import json
import os
import socket
import subprocess
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator
from urllib.request import ProxyHandler, Request, build_opener

from codex_cli import (HEADER, RESULTS, check_labels, output_schema,
                       request_data)

MODEL = "Qwen3VL-4B-Instruct-Q4_K_M.gguf"
PROJECTOR = "mmproj-Qwen3VL-4B-Instruct-F16.gguf"
LOCAL = build_opener(ProxyHandler({}))


@contextmanager
def server(root: Path) -> Iterator[str]:
    """Start llama-server from a local Windows CUDA build."""
    root = root.resolve()
    binary = next((root / "bin").rglob("llama-server.exe"), None)
    if not binary:
        raise FileNotFoundError(root / "bin" / "llama-server.exe")
    for path in (root / MODEL, root / PROJECTOR):
        if not path.is_file():
            raise FileNotFoundError(path)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    cmd = [str(binary), "-m", str(root / MODEL), "--mmproj",
           str(root / PROJECTOR), "--alias", "qwen3-vl", "--host",
           "127.0.0.1", "--port", str(port), "-c", "8192", "-np", "1",
           "-t", "4", "--no-warmup", "-ngl", "all"]
    env = os.environ.copy()
    dirs = {str(p.parent) for p in (root / "bin").rglob("*.dll")}
    env["PATH"] = os.pathsep.join([*sorted(dirs), env["PATH"]])
    proc = subprocess.Popen(cmd, cwd=binary.parent, env=env,
                            creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        deadline = time.monotonic() + 150
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                raise RuntimeError("llama-server stopped during startup")
            try:
                with LOCAL.open(url + "/health", timeout=2) as response:
                    if json.load(response).get("status") == "ok":
                        break
            except OSError:
                pass
            time.sleep(0.5)
        else:
            raise TimeoutError("llama-server startup")
        yield url
    finally:
        if proc.poll() is None:
            proc.terminate()
        proc.wait(timeout=20)


def predict(url: str, name: str, rules: str) -> dict:
    prompt, images = request_data([name], rules)
    picture = images[0].read_bytes()
    image = "data:image/jpeg;base64," + base64.b64encode(picture).decode()
    content = [{"type": "image_url", "image_url": {"url": image}},
               {"type": "text", "text": prompt}]
    schema = output_schema([name])
    fmt = {"name": "labels", "schema": schema, "strict": True}
    params = dict(model="qwen3-vl", temperature=0, seed=42,
                  messages=[dict(role="user", content=content)],
                  max_tokens=256,
                  response_format=dict(type="json_schema", json_schema=fmt))
    request = Request(url + "/v1/chat/completions",
                      data=json.dumps(params).encode(),
                      headers={"Content-Type": "application/json"})
    started = datetime.now(timezone.utc).isoformat()
    start = time.perf_counter()
    with LOCAL.open(request, timeout=180) as response:
        reply = json.load(response)
    seconds = round(time.perf_counter() - start, 3)
    choice = reply["choices"][0]
    if choice["finish_reason"] != "stop":
        raise ValueError(f"Incomplete answer for {name}")
    answers = json.loads(choice["message"]["content"])
    check_labels(answers, schema)
    return dict(start=started, seconds=seconds, answers=answers,
                usage=reply["usage"], timings=reply.get("timings", {}),
                prompt_hash=hashlib.sha256(prompt.encode()).hexdigest(),
                image_hash=hashlib.sha256(picture).hexdigest())


def run_local(videos: list[str], rules: str, root: Path) -> dict:
    folder = RESULTS / "runs" / f"qwen-{time.time_ns()}"
    folder.mkdir(parents=True)
    rows = []
    with server(root) as url:
        start = time.perf_counter()
        for name in videos:
            row = predict(url, name, rules)
            path = folder / f"{name}.json"
            path.write_text(json.dumps(row), encoding="utf-8")
            rows.append(row)
        elapsed = round(time.perf_counter() - start, 3)
    run = dict(model=MODEL, mmproj=PROJECTOR, batch_size=1, workers=1,
               temperature=0, seed=42, context=8192, requests=rows,
               seconds=round(sum(r["seconds"] for r in rows), 3),
               wall_seconds=elapsed,
               header_hash=hashlib.sha256(HEADER.encode()).hexdigest(),
               rules_hash=hashlib.sha256(rules.encode()).hexdigest())
    (folder / "run.json").write_text(json.dumps(run), encoding="utf-8")
    return run


def load_local(rules: str) -> dict:
    run = json.loads((RESULTS / "qwen.json").read_text(encoding="utf-8"))
    header_hash = hashlib.sha256(HEADER.encode()).hexdigest()
    rules_hash = hashlib.sha256(rules.encode()).hexdigest()
    if (run["model"] != MODEL or run["mmproj"] != PROJECTOR
            or run["header_hash"] != header_hash
            or run["rules_hash"] != rules_hash):
        raise ValueError("Mismatched Qwen run")
    return run
