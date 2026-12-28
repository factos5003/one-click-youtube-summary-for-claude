"""Live test: start the server as Claude does and fetch one video's captions.

Run from the project folder: uv run python tests/smoke_test.py "<YouTube link>"
"""
import json
import pathlib
import subprocess
import sys
import time

if len(sys.argv) != 2:
    sys.exit(__doc__)

server = pathlib.Path(__file__).resolve().parent.parent / "src" / "server.py"
process = subprocess.Popen(
    [sys.executable, str(server)],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    cwd=pathlib.Path.home(),
    encoding="utf-8",
)


def send(message):
    process.stdin.write(json.dumps({"jsonrpc": "2.0", **message}) + "\n")
    process.stdin.flush()


def ask(number, method, params):
    send({"id": number, "method": method, "params": params})
    for text in process.stdout:
        reply = json.loads(text)
        if reply.get("id") == number:
            if "error" in reply:
                sys.exit(f"FAILED: {reply['error']}")
            return reply["result"]
    sys.exit("FAILED: the server stopped")


try:
    ask(1, "initialize", {
        "protocolVersion": "2025-06-18",
        "capabilities": {},
        "clientInfo": {"name": "smoke-test", "version": "1"},
    })
    send({"method": "notifications/initialized"})
    print("tools:", [tool["name"] for tool in ask(2, "tools/list", {})["tools"]])
    begun = time.perf_counter()
    result = ask(3, "tools/call",
                 {"name": "get_youtube_captions", "arguments": {"link": sys.argv[1]}})
    text = result["content"][0]["text"]
    if text.startswith("ERROR:"):
        sys.exit("FAILED: " + text.splitlines()[0])
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"OK: {len(text)} characters in {time.perf_counter() - begun:.1f}s")
    print(next(row for row in text.splitlines() if row.startswith("Title:")))
finally:
    process.terminate()
