"""Local run: python dev.py  (reads .env), then open http://127.0.0.1:8000"""
import os, sys, pathlib, importlib.util
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
root=pathlib.Path(__file__).resolve().parent
if (root/".env").exists():
    for l in (root/".env").read_text(encoding="utf-8").splitlines():
        if "=" in l and not l.startswith("#"):
            k,v=l.split("=",1)
            if v.strip(): os.environ.setdefault(k.strip(),v.strip())
spec=importlib.util.spec_from_file_location("api",root/"api"/"index.py"); api=importlib.util.module_from_spec(spec); spec.loader.exec_module(api)
class H(SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=str(root/"public"),**k)
    do_POST=api.handler.do_POST
    def log_message(s,*a): pass
if __name__=="__main__": ThreadingHTTPServer(("127.0.0.1",int(os.environ.get("PORT",8000))),H).serve_forever()
