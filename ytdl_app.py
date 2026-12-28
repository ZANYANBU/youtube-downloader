"""YouTube Downloader: paste a link, get one MP4 (up to 4K) with sound, in Downloads.

A page served only to this computer, shown in its own window (window.swift on a Mac, Edge on Windows).
yt-dlp downloads, ffmpeg joins video and audio. The server closes itself a few minutes after the window is
closed, once no download is running.
"""
import json
import os
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT = 8791
URL = f"http://127.0.0.1:{PORT}"
OUT = Path.home() / "Downloads"
IDLE_SECONDS = 300
WINDOWS = sys.platform == "win32"

# An app opened by double-click does not get the terminal's PATH.
WINGET = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/WinGet"
EXTRA = [WINGET / "Links", *WINGET.glob("Packages/yt-dlp.FFmpeg*/*/bin")] if WINDOWS else [
    Path("/opt/homebrew/bin"), Path("/usr/local/bin")]
os.environ["PATH"] = os.pathsep.join([*map(str, EXTRA), os.environ["PATH"]])

job = {"state": "idle", "text": "", "percent": 0}
lock = threading.Lock()
last_seen = time.time()


def command(link):
    return [
        "yt-dlp", "--no-playlist", "--newline", "--no-quiet", "--progress", "--encoding", "utf-8",
        # VP9 over AV1: an M1 Mac plays 4K VP9 in hardware, but not AV1.
        "-f", "bv*+ba[ext=m4a]/bv*+ba/b", "-S", "res:2160,fps,vcodec:vp9,proto:https",
        "--merge-output-format", "mp4",
        "-o", str(OUT / "%(title).150B [%(id)s].%(ext)s"),
        "--progress-template", "download:PROGRESS|%(progress._percent_str)s|%(progress._speed_str)s|%(progress._eta_str)s",
        "--print", "after_move:DONE|%(width)sx%(height)s|%(filepath)s",
        "--", link,
    ]


def download(link):
    error, done = "", None
    try:
        p = subprocess.Popen(command(link), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             encoding="utf-8", errors="replace",
                             creationflags=subprocess.CREATE_NO_WINDOW if WINDOWS else 0)
        for line in p.stdout:
            line = line.strip()
            if line.startswith("PROGRESS|"):
                _, pct, speed, eta = (x.strip() for x in line.split("|", 3))
                try:
                    job["percent"] = float(pct.rstrip("%"))
                except ValueError:
                    pass
                job["text"] = f"{pct} at {speed}, {eta} left"
            elif line.startswith("DONE|"):
                done = line.split("|", 2)[1:]
            elif line.startswith("[Merger]"):
                job["text"] = "Joining video and audio…"
            elif line.startswith("ERROR:"):
                error = line
        p.wait()
        if p.returncode == 0 and done:
            job.update(state="done", percent=100, text=f"Saved in {done[0]}: {done[1]}")
        else:
            job.update(state="error", text=error or "The download did not finish.")
    except FileNotFoundError:
        job.update(state="error", text="yt-dlp is not installed on this computer.")


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><title>YouTube Downloader</title>
<link rel="icon" href="/icon.ico">
<meta name="viewport" content="width=device-width">
<style>
:root{color-scheme:light dark}
body{font:17px/1.5 system-ui,sans-serif;max-width:640px;margin:0 auto;padding:44px 28px;box-sizing:border-box}
h1{font-size:28px;margin:0 0 4px}p{margin:0 0 20px;opacity:.75}
form{display:flex;gap:10px}
input{flex:1;min-width:0;font:inherit;padding:12px 14px;border:1px solid #8888;border-radius:10px}
button{font:inherit;font-weight:600;padding:12px 20px;border:0;border-radius:10px;background:#c4161c;color:#fff;cursor:pointer}
button:disabled{opacity:.5;cursor:default}
progress{width:100%;height:12px;margin-top:26px;accent-color:#c4161c}
#text{margin-top:8px;overflow-wrap:anywhere;opacity:1}
</style>
<h1>YouTube Downloader</h1><p>Up to 4K with sound, saved as one MP4 in Downloads.</p>
<form><input id="link" type="url" required autofocus aria-label="YouTube link" placeholder="Paste a YouTube link">
<button>Download</button></form>
<progress max="100" value="0" hidden></progress><p id="text" role="status"></p>
<script>
const $=s=>document.querySelector(s)
async function poll(){
  try{
    const j=await(await fetch('/status')).json()
    $('progress').hidden=j.state==='idle'||j.state==='error'
    $('progress').value=j.percent
    $('#text').textContent=j.text
    $('button').disabled=j.state==='running'
  }catch{$('#text').textContent='The app has closed. Open it again to download.'}
}
$('form').onsubmit=async e=>{
  e.preventDefault()
  await fetch('/download',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({link:$('#link').value.trim()})})
  poll()
}
poll();setInterval(poll,1000)
</script></html>"""


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body, kind="application/json"):
        data = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def local(self):
        """Only our own page may talk to the app, not another website open in the browser."""
        return (self.headers.get("Host") == f"127.0.0.1:{PORT}"
                and self.headers.get("Origin", URL) == URL)

    def do_GET(self):
        global last_seen
        if not self.local():
            return self.reply(403, "{}")
        last_seen = time.time()
        if self.path == "/status":
            return self.reply(200, json.dumps(job))
        if self.path == "/icon.ico":  # Windows shows it on the window and the taskbar
            icon = Path(__file__).with_name("icon.ico")
            return self.reply(200, icon.read_bytes(), "image/x-icon") if icon.exists() else self.reply(404, "{}")
        self.reply(200, PAGE, "text/html; charset=utf-8")

    def do_POST(self):
        if not self.local() or self.headers.get("Content-Type") != "application/json":
            return self.reply(403, "{}")
        link = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["link"]
        with lock:
            if job["state"] == "running":
                return self.reply(409, "{}")
            if not link.startswith(("https://", "http://")):
                job.update(state="error", text="That is not a link.")
                return self.reply(400, "{}")
            job.update(state="running", percent=0, text="Starting…")
        threading.Thread(target=download, args=(link,), daemon=True).start()
        self.reply(200, "{}")

    def log_message(self, *args):
        pass


class Server(ThreadingHTTPServer):
    # On Windows, address reuse would let a second copy take the same port.
    allow_reuse_address = not WINDOWS


def close_when_idle(server):
    while job["state"] == "running" or time.time() - last_seen < IDLE_SECONDS:
        time.sleep(5)
    server.shutdown()


def show():
    if "--no-browser" in sys.argv:
        return
    edge = Path(os.environ.get("ProgramFiles(x86)", "")) / "Microsoft/Edge/Application/msedge.exe"
    if WINDOWS and edge.exists():  # a window of its own, without tabs or an address bar
        subprocess.Popen([str(edge), f"--app={URL}", "--window-size=700,400"])
    else:
        webbrowser.open(URL)


def main():
    try:
        server = Server(("127.0.0.1", PORT), Handler)
    except OSError:  # already running: just show it
        show()
        return
    threading.Thread(target=close_when_idle, args=(server,), daemon=True).start()
    show()
    server.serve_forever()


if __name__ == "__main__":
    main()
