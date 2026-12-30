#!/usr/bin/env python3
"""Render the infographic with headless Chrome at 1600x960 CSS px and 2x scale."""
import asyncio
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import websockets

BASE = Path(__file__).resolve().parent
SOURCE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else BASE / "bend-real-projects.html"
OUTPUT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else BASE / "bend-real-projects.png"


async def capture(ws_url):
    async with websockets.connect(ws_url, max_size=100_000_000) as ws:
        seq = 0

        async def call(method, params=None):
            nonlocal seq
            seq += 1
            await ws.send(json.dumps({"id": seq, "method": method, "params": params or {}}))
            while True:
                msg = json.loads(await asyncio.wait_for(ws.recv(), 30))
                if msg.get("id") == seq:
                    if "error" in msg:
                        raise RuntimeError(msg["error"])
                    return msg.get("result", {})

        await call("Emulation.setDeviceMetricsOverride", {
            "width": 1600, "height": 960, "deviceScaleFactor": 2, "mobile": False,
        })
        await call("Page.enable")
        await call("Page.navigate", {"url": SOURCE.as_uri()})
        await asyncio.sleep(1)
        result = await call("Runtime.evaluate", {
            "expression": """(async () => {
              await document.fonts.ready;
              await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
              const issues = [];
              for (const e of document.querySelectorAll('body *')) {
                const r = e.getBoundingClientRect();
                if (r.width && (r.right > 1600.5 || r.bottom > 960.5 || r.left < -0.5 || r.top < -0.5))
                  issues.push('outside canvas: ' + e.className + ' ' + e.textContent.slice(0, 60));
                const p = e.parentElement;
                if (p && (p.matches('.row, .rt, .kpi, .cols') || e.matches('.sl, .wl-badge, .cv'))) {
                  const q = p.getBoundingClientRect();
                  if (r.width && (r.right > q.right + 1 || r.left < q.left - 1 ||
                                  r.bottom > q.bottom + 1 || r.top < q.top - 1))
                    issues.push('overflow: ' + e.className + ' / ' + p.className + ' : ' + e.textContent.slice(0, 80));
                }
              }
              return {issues, layout: [...document.querySelectorAll('.header,.kpi-row,.panel,.row,.footer')]
                .map(e => {const r=e.getBoundingClientRect(); return e.className + ':' + Math.round(r.top) + '-' + Math.round(r.bottom);})};
            })()""",
            "awaitPromise": True,
            "returnByValue": True,
        })
        print(json.dumps(result.get("result", {}).get("value"), indent=1))
        shot = await call("Page.captureScreenshot", {
            "format": "png",
            "clip": {"x": 0, "y": 0, "width": 1600, "height": 960, "scale": 1},
            "captureBeyondViewport": False,
        })
        OUTPUT.write_bytes(base64.b64decode(shot["data"]))


def main():
    chrome = os.environ.get("CHROME") or next(
        (shutil.which(n) for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser") if shutil.which(n)),
        None,
    )
    if not chrome:
        raise SystemExit("Chrome not found; set CHROME to its executable.")
    profile = tempfile.mkdtemp(prefix="bend-real-chrome-")
    proc = subprocess.Popen([
        chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
        "--no-first-run", "--disable-extensions", f"--user-data-dir={profile}",
        "--remote-debugging-port=0", "about:blank",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        port_file = Path(profile) / "DevToolsActivePort"
        for _ in range(150):
            if port_file.exists():
                break
            time.sleep(0.1)
        port = port_file.read_text().splitlines()[0]
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/json") as r:
            pages = json.load(r)
        page = next(p for p in pages if p["type"] == "page")
        asyncio.run(capture(page["webSocketDebuggerUrl"]))
        print(OUTPUT)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        shutil.rmtree(profile, ignore_errors=True)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        subprocess.run([sys.executable, str(BASE / "gen.py")], check=True)
    main()
