#!/usr/bin/env python3
"""Minimal CDP client: run JS expressions in the SP renderer."""
import base64, json, os, socket, struct, sys, time, urllib.request

class Ws:
    def __init__(self, url):
        hostport, path = url[5:].split("/", 1)
        host, port = hostport.split(":")
        self.sock = socket.create_connection((host, int(port)), timeout=60)
        key = base64.b64encode(os.urandom(16)).decode()
        req = (f"GET /{path} HTTP/1.1\r\nHost: {hostport}\r\nUpgrade: websocket\r\n"
               f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
        self.sock.sendall(req.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.sock.recv(4096)
        head, self.buf = buf.split(b"\r\n\r\n", 1)
        if b" 101 " not in head.split(b"\r\n")[0]:
            raise RuntimeError("handshake failed")
        self.id = 0

    def _recv(self, n):
        while len(self.buf) < n:
            self.buf += self.sock.recv(65536)
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def _send_frame(self, opcode, payload):
        header = bytes([0x80 | opcode]); n = len(payload); mask = os.urandom(4)
        if n < 126: header += bytes([0x80 | n])
        elif n < 65536: header += bytes([0x80 | 126]) + struct.pack(">H", n)
        else: header += bytes([0x80 | 127]) + struct.pack(">Q", n)
        self.sock.sendall(header + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))

    def send(self, method, params=None):
        self.id += 1
        self._send_frame(0x1, json.dumps({"id": self.id, "method": method, "params": params or {}}).encode())
        return self.id

    def wait(self, req_id, timeout=120):
        deadline = time.time() + timeout
        while time.time() < deadline:
            b1, b2 = self._recv(2)
            fin = b1 & 0x80; op = b1 & 0x0F; n = b2 & 0x7F
            if n == 126: n = struct.unpack(">H", self._recv(2))[0]
            elif n == 127: n = struct.unpack(">Q", self._recv(8))[0]
            payload = self._recv(n)
            if op == 0x8: raise RuntimeError("closed")
            if op in (0x1, 0x2):
                msg = json.loads(payload)
                if msg.get("id") == req_id: return msg
        raise TimeoutError


def connect():
    targets = json.load(urllib.request.urlopen("http://127.0.0.1:9222/json/list"))
    page = [t for t in targets if t["type"] == "page"][0]
    return Ws(page["webSocketDebuggerUrl"])


def run(ws, expr, await_promise=True):
    rid = ws.send("Runtime.evaluate", {"expression": expr, "awaitPromise": await_promise,
                                       "returnByValue": True, "timeout": 60000})
    msg = ws.wait(rid)
    res = msg.get("result", {})
    if "exceptionDetails" in res:
        return {"error": res["exceptionDetails"].get("exception", {}).get("description") or res["exceptionDetails"]}
    return res.get("result", {}).get("value")


if __name__ == "__main__":
    ws = connect()
    expr = sys.stdin.read()
    out = run(ws, expr)
    print(json.dumps(out, indent=1) if not isinstance(out, str) else out)
