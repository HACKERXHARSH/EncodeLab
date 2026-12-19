#!/usr/bin/env python3
"""Local Base64 / Base32 / Hex / URL encoder-decoder. Standard library only."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import quote, unquote, unquote_to_bytes
import base64, binascii, json, re, html

HOST = "127.0.0.1"
PORT = 8000
MAX_INPUT = 1_000_000  # 1 MB

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>EncodeLab — Local Encoding Toolkit</title>
<style>
:root{color-scheme:dark;--bg:#080d12;--panel:#101922;--line:#263542;--muted:#9aabba;--green:#35d39a;--white:#eef5f7}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at 80% 0,#123329 0,transparent 34%),var(--bg);color:var(--white);font:15px/1.5 system-ui,Segoe UI,Arial}
main{max-width:1000px;margin:42px auto;padding:0 18px}.top{display:flex;align-items:center;gap:12px;margin-bottom:25px}.logo{width:44px;height:44px;border-radius:13px;background:#123e31;color:var(--green);display:grid;place-items:center;font-weight:900;font-size:20px}
h1{font-size:27px;margin:0;letter-spacing:-.7px}.sub{color:var(--muted);margin:3px 0 0}.panel{background:linear-gradient(145deg,#121e28,#0d151d);border:1px solid var(--line);border-radius:17px;padding:22px;margin:16px 0;box-shadow:0 12px 40px #0003}
label{display:block;color:#c7d4dc;font-weight:650;margin:0 0 8px}.row{display:flex;gap:12px;flex-wrap:wrap}.field{flex:1;min-width:190px}
select,textarea,input{width:100%;background:#091119;color:var(--white);border:1px solid #30414f;border-radius:10px;padding:12px;font:inherit;outline:none}
select:focus,textarea:focus{border-color:var(--green)}textarea{min-height:170px;resize:vertical;font-family:Consolas,monospace}
.actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}.btn{border:0;border-radius:10px;padding:11px 17px;background:var(--green);color:#062016;font-weight:800;cursor:pointer}.btn.secondary{background:#1d2b36;color:#e8f1f5;border:1px solid #354653}.btn:hover{filter:brightness(1.1)}
#result{min-height:130px}.status{color:var(--green);font-weight:700}.hint{color:var(--muted);font-size:13px;margin-top:9px}.pill{display:inline-block;padding:3px 9px;border:1px solid #355347;border-radius:30px;color:var(--green);font-size:12px;margin-left:8px}
footer{color:#748695;text-align:center;font-size:12px;margin:25px 0}.error{color:#ff9b9b}
@media(max-width:600px){main{margin:24px auto}.panel{padding:16px}h1{font-size:23px}}
</style></head>
<body><main>
<div class="top"><div class="logo">E</div><div><h1>EncodeLab <span class="pill">LOCAL TOOL</span></h1><p class="sub">Encode, decode and identify common text encodings — runs on your computer.</p></div></div>
<section class="panel">
<div class="row">
<div class="field"><label for="format">Encoding format</label><select id="format"><option value="auto">Auto-detect (decode)</option><option value="base64">Base64</option><option value="base32">Base32</option><option value="hex">Hexadecimal</option><option value="url">URL encoding</option></select></div>
<div class="field"><label for="operation">Operation</label><select id="operation"><option value="decode">Decode</option><option value="encode">Encode</option></select></div>
</div>
<label for="input" style="margin-top:17px">Input text</label>
<textarea id="input" placeholder="Paste text to encode, or encoded data to decode..."></textarea>
<div class="actions"><button class="btn" id="run">Run tool</button><button class="btn secondary" id="swap">Use output as input</button><button class="btn secondary" id="clear">Clear</button></div>
<p class="hint">Tip: Auto-detect is for decoding. If a value could match multiple formats, the tool reports ambiguity rather than pretending to know.</p>
</section>
<section class="panel">
<div class="row" style="justify-content:space-between;align-items:center"><label for="result">Output</label><button class="btn secondary" id="copy">Copy output</button></div>
<textarea id="result" readonly placeholder="Your result will appear here..."></textarea>
<div id="status" class="hint" aria-live="polite">Ready. Your input is processed locally.</div>
</section>
<footer>No external services • No database • Standard Python library only • Input limit: 1 MB</footer>
</main>
<script>
const $=id=>document.getElementById(id);
async function run(){
 const payload={format:$('format').value,operation:$('operation').value,text:$('input').value};
 $('status').textContent='Processing...'; $('status').className='hint';
 try{
  const r=await fetch('/api/process',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  const d=await r.json(); $('result').value=d.output||'';
  $('status').textContent=d.message||'Completed'; $('status').className=d.ok?'hint status':'hint error';
 }catch(e){$('status').textContent='Could not contact local app. Restart app.py and refresh.';$('status').className='hint error'}
}
$('run').onclick=run;
$('clear').onclick=()=>{$('input').value='';$('result').value='';$('status').textContent='Cleared.';$('status').className='hint'};
$('swap').onclick=()=>{$('input').value=$('result').value;$('operation').value='decode';$('format').value='auto';$('result').value='';$('status').textContent='Output moved to input.'};
$('copy').onclick=async()=>{if(!$('result').value)return;try{await navigator.clipboard.writeText($('result').value);$('status').textContent='Output copied.'}catch(e){$('status').textContent='Clipboard unavailable; select and copy the output manually.'}};
$('operation').onchange=()=>{if($('operation').value==='encode'&&$('format').value==='auto')$('format').value='base64'};
$('format').onchange=()=>{if($('format').value==='auto')$('operation').value='decode'};
</script></body></html>"""

def encode_text(text, fmt):
    raw = text.encode("utf-8")
    if fmt == "base64": return base64.b64encode(raw).decode("ascii")
    if fmt == "base32": return base64.b32encode(raw).decode("ascii")
    if fmt == "hex": return raw.hex()
    if fmt == "url": return quote(text, safe="")
    raise ValueError("Choose Base64, Base32, Hex or URL encoding.")

def decode_bytes(text, fmt):
    compact = re.sub(r"\s+", "", text)
    if fmt == "base64":
        if not compact: return b""
        return base64.b64decode(compact, validate=True)
    if fmt == "base32":
        if not compact: return b""
        compact = compact.upper()
        compact += "=" * ((8 - len(compact) % 8) % 8)
        return base64.b32decode(compact, casefold=True)
    if fmt == "hex":
        if not compact: return b""
        return bytes.fromhex(compact)
    if fmt == "url":
        return unquote_to_bytes(text.replace("+", " "))
    raise ValueError("Unknown format.")

def looks_printable(data):
    try:
        s = data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return all(ch.isprintable() or ch in "\r\n\t" for ch in s)

def detect_format(text):
    s = text.strip()
    if not s: raise ValueError("Enter some encoded text first.")
    candidates = []
    # URL: require at least one valid percent escape to avoid classifying ordinary text.
    if re.search(r"%[0-9a-fA-F]{2}", s):
        try:
            b = unquote_to_bytes(s.replace("+", " "))
            if looks_printable(b): candidates.append(("url", b))
        except Exception:
            pass
    compact = re.sub(r"\s+", "", s)
    # Hex is only considered when it has a clear hex signature and even length.
    if len(compact) >= 2 and len(compact) % 2 == 0 and re.fullmatch(r"[0-9a-fA-F]+", compact):
        try:
            b = bytes.fromhex(compact)
            if looks_printable(b): candidates.append(("hex", b))
        except ValueError:
            pass
    # Base32 has a restricted alphabet and valid block/padding structure.
    if re.fullmatch(r"[A-Za-z2-7]+=*", compact) and len(compact.rstrip("=")) >= 8:
        try:
            padded = compact.upper()
            padded += "=" * ((8 - len(padded) % 8) % 8)
            b = base64.b32decode(padded, casefold=True)
            if looks_printable(b): candidates.append(("base32", b))
        except (binascii.Error, ValueError):
            pass
    # Base64: validate strictly and require a meaningful encoded length.
    if len(compact) >= 4 and re.fullmatch(r"[A-Za-z0-9+/]*={0,2}", compact) and len(compact) % 4 == 0:
        try:
            b = base64.b64decode(compact, validate=True)
            if looks_printable(b): candidates.append(("base64", b))
        except (binascii.Error, ValueError):
            pass
    # Deduplicate equivalent candidates.
    unique = {}
    for fmt, data in candidates: unique[(fmt, data)] = (fmt, data)
    candidates = list(unique.values())
    if not candidates:
        raise ValueError("No confident match found. Select the format manually, or check that the input is complete.")
    if len(candidates) > 1:
        names = ", ".join(fmt.upper() for fmt, _ in candidates)
        raise ValueError("Ambiguous input: it matches more than one format (" + names + "). Select the format manually.")
    return candidates[0]

def process(payload):
    if not isinstance(payload, dict): raise ValueError("Invalid request.")
    text = payload.get("text", "")
    fmt = payload.get("format", "auto")
    operation = payload.get("operation", "decode")
    if not isinstance(text, str): raise ValueError("Input must be text.")
    if len(text.encode("utf-8")) > MAX_INPUT: raise ValueError("Input is too large. Maximum size is 1 MB.")
    if operation not in ("encode", "decode"): raise ValueError("Choose encode or decode.")
    if operation == "encode":
        if fmt == "auto": fmt = "base64"
        return encode_text(text, fmt), fmt, "Text encoded successfully."
    if fmt == "auto":
        fmt, data = detect_format(text)
    else:
        data = decode_bytes(text, fmt)
    try:
        output = data.decode("utf-8")
        note = "Decoded as UTF-8 text."
    except UnicodeDecodeError:
        output = data.hex()
        note = "Decoded bytes are not valid UTF-8; output shown as hexadecimal."
    return output, fmt, note

class Handler(BaseHTTPRequestHandler):
    def send_body(self, status, body, content_type):
        encoded = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.send_body(200, PAGE, "text/html")
        else:
            self.send_body(404, "Not found", "text/plain")

    def do_POST(self):
        if self.path != "/api/process":
            self.send_body(404, json.dumps({"ok":False,"message":"Not found"}), "application/json")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 0 or length > MAX_INPUT + 10000:
                raise ValueError("Request too large. Maximum input is 1 MB.")
            raw = self.rfile.read(length)
            payload = json.loads(raw.decode("utf-8"))
            output, fmt, message = process(payload)
            result = {"ok":True,"output":output,"format":fmt,"message":message + " Detected/used: " + fmt.upper() + "."}
            self.send_body(200, json.dumps(result), "application/json")
        except Exception as exc:
            self.send_body(400, json.dumps({"ok":False,"output":"","message":str(exc)}), "application/json")

    def log_message(self, fmt, *args):
        # Keep the terminal output simple; never log submitted text.
        print("[local server] " + (fmt % args))

if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print("\\nEncodeLab is running locally.")
    print("Open: http://127.0.0.1:8000")
    print("Press Ctrl+C to stop.\\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\\nServer stopped.")
        server.server_close()
