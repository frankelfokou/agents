#!/usr/bin/env python3
"""Install a Super Productivity plugin ZIP over the Chrome DevTools Protocol.

Standard library only (no node, no websockets package) so it runs on the Mac too.

  python3 sp-plugin-install.py <plugin.zip> [--port 9222]

Flow: open #/config -> click the "Plugins" entry -> set the file input via
DOM.setFileInputFiles -> accept the security dialog -> read the plugin cache.
"""
import base64
import json
import os
import socket
import struct
import sys
import time
import urllib.request


class Ws:
    def __init__(self, url):
        assert url.startswith("ws://")
        hostport, path = url[5:].split("/", 1)
        host, port = hostport.split(":")
        self.sock = socket.create_connection((host, int(port)), timeout=30)
        key = base64.b64encode(os.urandom(16)).decode()
        req = (
            f"GET /{path} HTTP/1.1\r\n"
            f"Host: {hostport}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise RuntimeError("handshake closed")
            buf += chunk
        head, self.buf = buf.split(b"\r\n\r\n", 1)
        if b" 101 " not in head.split(b"\r\n")[0]:
            raise RuntimeError("handshake failed: " + head[:200].decode(errors="replace"))
        self.id = 0

    def _recv(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise RuntimeError("socket closed")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def _send_frame(self, opcode, payload):
        header = bytes([0x80 | opcode])
        n = len(payload)
        mask = os.urandom(4)
        if n < 126:
            header += bytes([0x80 | n])
        elif n < 65536:
            header += bytes([0x80 | 126]) + struct.pack(">H", n)
        else:
            header += bytes([0x80 | 127]) + struct.pack(">Q", n)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(header + mask + masked)

    def send(self, method, params=None):
        self.id += 1
        msg = {"id": self.id, "method": method, "params": params or {}}
        self._send_frame(0x1, json.dumps(msg).encode())
        return self.id

    def wait(self, req_id, timeout=60):
        deadline = time.time() + timeout
        while time.time() < deadline:
            self.sock.settimeout(max(1, deadline - time.time()))
            b1, b2 = self._recv(2)
            opcode = b1 & 0x0F
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack(">H", self._recv(2))[0]
            elif length == 127:
                length = struct.unpack(">Q", self._recv(8))[0]
            payload = self._recv(length)
            if opcode == 0x9:  # ping
                self._send_frame(0xA, payload)
                continue
            if opcode == 0x8:
                raise RuntimeError("websocket closed by peer")
            if opcode != 0x1:
                continue
            msg = json.loads(payload.decode())
            if msg.get("id") == req_id:
                return msg
        raise TimeoutError(f"no answer for {req_id}")


def eval_js(ws, expression, timeout=60):
    rid = ws.send(
        "Runtime.evaluate",
        {
            "expression": expression,
            "awaitPromise": True,
            "returnByValue": True,
            "userGesture": True,
            "timeout": timeout * 1000,
        },
    )
    res = ws.wait(rid, timeout + 10)
    if "error" in res:
        raise RuntimeError(str(res["error"]))
    result = res.get("result", {})
    if result.get("exceptionDetails"):
        raise RuntimeError(str(result["exceptionDetails"])[:500])
    return result.get("result", {}).get("value")


def wait_for(callable_, timeout, step=1.0, label=""):
    end = time.time() + timeout
    while time.time() < end:
        try:
            if callable_():
                return True
        except Exception:
            pass
        time.sleep(step)
    raise TimeoutError("timeout waiting for " + label)


PAGE = (
    "(()=>{const p=[...document.querySelectorAll('mat-tab-body')]"
    ".find(x=>x.getAttribute('aria-hidden')==='false');return p?p.innerText.slice(0,2000):''})()"
)
LIST = """(async()=>{
 const db=await new Promise(res=>{const r=indexedDB.open('SUPPluginCache');r.onsuccess=()=>res(r.result)});
 const store=db.transaction('plugins','readonly').objectStore('plugins');
 const keys=await new Promise(res=>{const q=store.getAllKeys();q.onsuccess=()=>res(q.result)});
 const out=[];
 for(const k of keys){
  const rec=await new Promise(res=>{const q=store.get(k);q.onsuccess=()=>res(q.result)});
  let m={};try{m=JSON.parse(rec.manifest)}catch(e){}
  out.push(k+' v'+m.version);
 }
 return out.sort().join(', ');
})()"""


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(
            "usage: sp-plugin-install.py <plugin.zip> [--port 9222]\n"
            "start the app with --remote-debugging-port=9222 first"
        )
    zip_path = os.path.abspath(args[0])
    port = 9222
    if "--port" in sys.argv:
        port = int(sys.argv[sys.argv.index("--port") + 1])
    if not os.path.exists(zip_path):
        sys.exit("zip not found: " + zip_path)

    try:
        tabs = json.load(
            urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=10)
        )
    except OSError as err:
        sys.exit(
            f"CDP not reachable on 127.0.0.1:{port} ({err}). "
            "Start the app with --remote-debugging-port=9222 first."
        )
    page = next(t for t in tabs if t["type"] == "page")
    ws = Ws(page["webSocketDebuggerUrl"])
    print("target:", page["url"][-60:])

    # 1. settings page
    if not eval_js(ws, "location.hash") == "#/config":
        eval_js(ws, "location.hash='#/config'")
    time.sleep(2)

    # 2. plugins section
    if not eval_js(ws, "!!document.querySelector('input[type=file][accept=\".zip\"]')"):
        clicked = eval_js(
            ws,
            """(()=>{const s=[...document.querySelectorAll('span')]
                 .find(e=>/^plugins?$/i.test((e.textContent||'').trim()));
               if(!s) return 'no Plugins entry';
               const c=s.closest('a,button,[role=tab],li,div[tabindex]')||s.parentElement;
               c.click(); return 'clicked';})()""",
        )
        print("nav:", clicked)
    wait_for(
        lambda: eval_js(ws, "!!document.querySelector('input[type=file][accept=\".zip\"]')"),
        20,
        label="plugin file input",
    )

    # 3. feed the file to the input
    ws.send("DOM.enable")
    doc = ws.wait(ws.send("DOM.getDocument", {"depth": -1}))
    root = doc["result"]["root"]["nodeId"]
    q = ws.wait(
        ws.send(
            "DOM.querySelector",
            {"nodeId": root, "selector": 'input[type=file][accept=".zip"]'},
        )
    )
    node = q["result"].get("nodeId")
    if not node:
        sys.exit("file input not found")
    res = ws.wait(ws.send("DOM.setFileInputFiles", {"files": [zip_path], "nodeId": node}))
    if "error" in res:
        sys.exit("setFileInputFiles: " + json.dumps(res["error"]))
    # 4. security dialog (the change handler can take several seconds)
    dialog = None
    for _ in range(20):
        time.sleep(1)
        dialog = eval_js(
            ws,
            """(()=>{const d=document.querySelector('mat-dialog-container');
               return d?d.innerText.replace(/\\n+/g,' | ').slice(0,200):null})()""",
        )
        if dialog:
            break
    if dialog:
        print("dialog:", dialog)
        clicked = eval_js(
            ws,
            """(()=>{const d=document.querySelector('mat-dialog-container');
               const btns=[...d.querySelectorAll('button')].filter(b=>!b.disabled);
               const texts=btns.map(b=>(b.textContent||'').trim());
               const t=btns.find(b=>/^(Install Plugin|Install|Installa|OK|Confirm)\\b/i.test((b.textContent||'').trim()))
                 || btns[btns.length-1];
               if(!t) return 'no button '+JSON.stringify(texts);
               t.click(); return 'clicked '+t.textContent.trim()+' / '+JSON.stringify(texts);})()""",
        )
        print("confirm:", clicked)
        time.sleep(4)

    snack = eval_js(
        ws,
        """(()=>[...document.querySelectorAll('.mat-mdc-snack-bar-label,simple-snack-bar')]
             .map(e=>e.innerText).join(' | '))()""",
    )
    print("snack:", json.dumps(snack))
    print("installed:", eval_js(ws, LIST))
    panel = eval_js(ws, PAGE)
    if panel:
        print("panel:", panel[:600].replace("\n", " | "))


if __name__ == "__main__":
    main()
