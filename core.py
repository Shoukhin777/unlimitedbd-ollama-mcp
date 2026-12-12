# Created and owned by Shoukhin.
"""Bounded GET-only client for one operator-selected origin."""
import json,http.client,ssl,time
from urllib.parse import urlsplit
from pathlib import Path
MAX_RESPONSE=2*1024*1024
def parse_origin(url,require_tls=False):
    if not isinstance(url,str) or not 1<=len(url)<=2048 or any(ord(c)<=32 or ord(c)==127 for c in url):raise ValueError("invalid origin")
    p=urlsplit(url)
    if p.scheme not in ("https","http") or not p.hostname or p.username is not None or p.password is not None or p.path not in ("","/") or p.query or p.fragment:raise ValueError("root origin required")
    if p.scheme!="https" and (require_tls or p.hostname not in ("127.0.0.1","::1")):raise ValueError("TLS required for non-loopback or protected origin")
    return p.scheme,p.hostname,p.port or (443 if p.scheme=="https" else 80)
def reject(_):raise ValueError("nonfinite JSON value")
def decode(raw):
    if len(raw)>MAX_RESPONSE:raise ValueError("response exceeds byte limit")
    return json.loads(raw.decode("utf-8"),parse_constant=reject)
class HttpSource:
    def __init__(self,origin,allowed,authorization=None,require_tls=False):
        self.scheme,self.host,self.port=parse_origin(origin,require_tls)
        self.allowed=frozenset(allowed)
        if authorization is not None and (not isinstance(authorization,str) or len(authorization)>8192 or not authorization.isascii() or any(ord(c)<32 or ord(c)==127 for c in authorization)):raise ValueError("invalid authorization value")
        self.authorization=authorization
    def get(self,path):
        if path not in self.allowed:raise ValueError("endpoint not allowlisted")
        if self.scheme=="https":conn=http.client.HTTPSConnection(self.host,self.port,timeout=5,context=ssl.create_default_context())
        else:conn=http.client.HTTPConnection(self.host,self.port,timeout=5)
        headers={"Accept":"application/json","Accept-Encoding":"identity","Connection":"close"}
        if self.authorization:headers["Authorization"]=self.authorization
        deadline=time.monotonic()+15
        try:
            conn.request("GET",path,headers=headers)
            response=conn.getresponse()
            if response.status!=200:raise ValueError("endpoint rejected request")
            if response.getheader("Content-Encoding","identity").lower()!="identity":raise ValueError("encoded body refused")
            n=response.getheader("Content-Length")
            if n is not None and (not n.isdecimal() or len(n)>10 or int(n)>MAX_RESPONSE):raise ValueError("invalid response length")
            parts=[];size=0
            while True:
                if time.monotonic()>deadline:raise TimeoutError("response deadline")
                b=response.read1(min(65536,MAX_RESPONSE+1-size))
                if not b:break
                parts.append(b);size+=len(b)
                if size>MAX_RESPONSE:raise ValueError("response exceeds byte limit")
            if n is not None and size!=int(n):raise ValueError("incomplete response")
            return decode(b"".join(parts))
        except (OSError,ValueError,http.client.HTTPException,UnicodeError,RecursionError):raise ValueError("approved endpoint query failed") from None
        finally:conn.close()
class FixtureSource:
    def __init__(self,path,allowed):
        with Path(path).open("rb") as f:d=decode(f.read(MAX_RESPONSE+1))
        if not isinstance(d,dict) or set(d)!=set(allowed):raise ValueError("fixture endpoints must match allowlist")
        self.data=d
    def get(self,path):
        if path not in self.data:raise ValueError("endpoint not allowlisted")
        return self.data[path]
def label(v,maxlen=256):
    if not isinstance(v,str) or not v.strip() or len(v)>maxlen:raise ValueError("invalid text field")
    return v
def uint(v):
    if type(v) is int and 0<=v<=2**64-1:return v
    if isinstance(v,str) and v.isascii() and v.isdecimal() and len(v)<=20 and int(v)<=2**64-1:return int(v)
    raise ValueError("invalid counter")
def records(v,limit=10000):
    if not isinstance(v,list) or len(v)>limit or any(not isinstance(x,dict) for x in v):raise ValueError("invalid response inventory")
    return v

PATHS=["/api/version","/api/tags","/api/ps"]
def version(src):
    d=src.get(PATHS[0])
    if not isinstance(d,dict):raise ValueError("invalid version response")
    return {"version":label(d.get("version"))}
def models(src,path,running=False):
    d=src.get(path)
    if not isinstance(d,dict):raise ValueError("invalid models response")
    out=[];seen=set()
    for x in records(d.get("models")):
        name=label(x.get("name") or x.get("model"));size=uint(x.get("size"))
        if name in seen:raise ValueError("duplicate model")
        seen.add(name);item={"name":name,"size_bytes":size}
        if running:item["size_vram_bytes"]=uint(x.get("size_vram"))
        out.append(item)
    return {"model_count":len(out),"models":sorted(out,key=lambda r:r["name"])}
def installed(src):return models(src,PATHS[1])
def running(src):return models(src,PATHS[2],True)
