#!/usr/bin/env python3
"""Open YapCut on a video and keep the notes in a file next to it.

    python3 yapcut.py video.mp4            notes go to video.mp4.notes.json
    python3 yapcut.py folder/              a prepared folder, see the README
    python3 yapcut.py video.mp4 --port 4900 --no-browser

Only this computer can reach the page. Needs Python 3.8 or later and nothing else.
"""
import argparse, json, mimetypes, os, re, sys, threading, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
STEMS = ("voice", "music", "fx")
# Your own categories and suggestions, shared by every video.
TAGS = os.environ.get("YAPCUT_TAGS") or os.path.expanduser("~/.yapcut-tags.json")

cli = argparse.ArgumentParser(description="Leave timestamped notes on a video.")
cli.add_argument("path", help="a video, or a folder with review/data.json")
cli.add_argument("--port", type=int, default=4870)
cli.add_argument("--no-browser", action="store_true", help="don't open the page")
args = cli.parse_args()

path = os.path.abspath(args.path)
files = {}
if os.path.isdir(path):
    review = os.path.join(path, "review")
    try:
        with open(os.path.join(review, "data.json"), encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        sys.exit(f"No review/data.json in {path}. Give a video file instead.")
    video = os.path.join(path, data["video"])
    notes_path = os.path.join(review, "notes.json")
    files = {f"/{s}.m4a": os.path.join(review, f"{s}.m4a") for s in STEMS}
    data["stems"] = all(os.path.exists(f) for f in files.values())
else:
    video, notes_path = path, path + ".notes.json"
    data = {"video": os.path.basename(path)}
if not os.path.isfile(video):
    sys.exit(f"There is no video at {video}")
data.setdefault("title", os.path.basename(video))
data["size"] = os.path.getsize(video)
files["/video"] = video

HOSTS = {f"localhost:{args.port}", f"127.0.0.1:{args.port}"}
lock = threading.Lock()


def load():
    if not os.path.exists(notes_path):
        return []
    with open(notes_path, encoding="utf-8") as f:
        return json.load(f)


def write(name, value):
    tmp = name + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(value, f, indent=1, ensure_ascii=False)
    os.replace(tmp, name)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *_):
        pass

    def allowed(self):
        """Other websites open in the same browser must not reach the notes or the video."""
        origin = self.headers.get("Origin")
        if self.headers.get("Host") in HOSTS and (not origin or origin.split("//")[-1] in HOSTS):
            return True
        self.close_connection = True
        self.send_error(403)
        return False

    def reply(self, body, kind="application/json"):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self.allowed():
            return
        url = self.path.split("?")[0]
        if url == "/":
            with open(os.path.join(HERE, "index.html"), encoding="utf-8") as f:
                page = f.read().replace("<!--server-->", '<meta name="yapcut-server">')
            return self.reply(page.encode(), "text/html; charset=utf-8")
        if url == "/data.json":
            return self.reply(json.dumps(data).encode())
        if url == "/notes":
            with lock:
                try:
                    notes = load()
                except ValueError:
                    return self.send_error(500, "The notes file is not valid JSON")
            return self.reply(json.dumps(notes).encode())
        if url == "/tags":
            try:
                with open(TAGS, encoding="utf-8") as f:
                    return self.reply(json.dumps(json.load(f)).encode())
            except (OSError, ValueError):
                return self.reply(b"null")
        if url in files and os.path.exists(files[url]):
            return self.send_file(files[url])
        self.send_error(404)

    def send_file(self, name):
        size = os.path.getsize(name)
        first, last, code = 0, size - 1, 200
        asked = re.match(r"bytes=(\d*)-(\d*)$", self.headers.get("Range") or "")
        if asked and (asked[1] or asked[2]):
            code = 206
            if asked[1]:
                first = int(asked[1])
                last = min(int(asked[2]), size - 1) if asked[2] else size - 1
            else:
                first = max(0, size - int(asked[2]))
            if first > last:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.send_header("Content-Length", "0")
                return self.end_headers()
        self.send_response(code)
        if code == 206:
            self.send_header("Content-Range", f"bytes {first}-{last}/{size}")
        self.send_header("Content-Type", mimetypes.guess_type(name)[0] or "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Content-Length", str(last - first + 1))
        self.end_headers()
        try:
            with open(name, "rb") as f:
                f.seek(first)
                left = last - first + 1
                while left > 0:
                    chunk = f.read(min(left, 1 << 18))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True

    def do_POST(self):
        if not self.allowed():
            return
        try:
            note = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)))
            if self.path == "/tags":
                if not isinstance(note, list):
                    raise ValueError
                with lock:
                    write(TAGS, note)
                return self.reply(b'{"ok": true}')
            key = str(note["id"])
            if self.path == "/notes":
                note["start"] = float(note["start"])
        except (ValueError, KeyError, TypeError):
            return self.send_error(400)
        if self.path not in ("/notes", "/delete"):
            return self.send_error(404)
        with lock:
            try:
                notes = load()
            except ValueError:
                return self.send_error(500, "The notes file is not valid JSON")
            old = next((n for n in notes if n["id"] == key), {})
            notes = [n for n in notes if n["id"] != key]
            if self.path == "/notes":
                notes.append({**old, **note})
            write(notes_path, sorted(notes, key=lambda n: n["start"]))
        self.reply(b'{"ok": true}')


try:
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
except OSError:
    sys.exit(f"Port {args.port} is in use. Add --port {args.port + 1}")
print(f"http://localhost:{args.port}\nNotes: {notes_path}\nCtrl+C to stop", flush=True)
if not args.no_browser:
    webbrowser.open(f"http://localhost:{args.port}")
try:
    server.serve_forever()
except KeyboardInterrupt:
    pass
