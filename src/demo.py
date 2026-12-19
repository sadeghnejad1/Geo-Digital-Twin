"""Read-only, loopback-only synthetic digital twin API and dashboard."""
from pathlib import Path
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit,parse_qs
import argparse,csv,json,math

BASE=Path(__file__).resolve().parents[1]
def readings(path:Path)->list[dict]:
    """Parse and validate synthetic environmental observations."""
    with path.open(encoding="utf-8",newline="") as f:
        result=[{"timestamp":r["timestamp_utc"],"rain":float(r["rain_mm"]),"moisture":float(r["soil_moisture_fraction"]),"ndvi":float(r["ndvi"])} for r in csv.DictReader(f)]
    if not result: raise ValueError("No readings")
    for r in result:
        datetime.fromisoformat(r["timestamp"])
        if not all(math.isfinite(r[k]) for k in ("rain","moisture","ndvi")) or r["rain"]<0 or not 0<=r["moisture"]<=1 or not -1<=r["ndvi"]<=1: raise ValueError("Invalid reading")
    if any(a["timestamp"]>=b["timestamp"] for a,b in zip(result,result[1:])): raise ValueError("Timestamps must increase")
    return result
def scenario(rows:list[dict],delta:float=0)->dict:
    """Compute a bounded illustrative index; not a calibrated hazard score."""
    if not rows or not math.isfinite(delta) or not -1<=delta<=1: raise ValueError("Invalid scenario")
    r=rows[-1];ndvi=max(-1,min(1,r["ndvi"]+delta))
    score=min(1,max(0,.4*min(1,r["rain"]/30)+.4*r["moisture"]+.2*(1-ndvi)/2))
    return {"label":"synthetic demonstration, not a warning","timestamp":r["timestamp"],"ndvi":ndvi,"illustrative_index":round(score,5)}

def handler(rows:list[dict])->type[BaseHTTPRequestHandler]:
    """Bind immutable sample readings to a GET-only HTTP handler."""
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self)->None:
            u=urlsplit(self.path)
            try:
                if u.path=="/":
                    self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8")
                    self.send_header("X-Content-Type-Options","nosniff")
                    self.send_header("Content-Security-Policy","default-src 'none'; script-src 'self'; connect-src 'self'; style-src 'self'; frame-ancestors 'none'")
                    self.end_headers();self.wfile.write((BASE/"web"/"index.html").read_bytes());return
                if u.path in ("/app.js","/style.css"):
                    p=BASE/"web"/u.path[1:];self.send_response(200)
                    self.send_header("Content-Type","application/javascript" if p.suffix==".js" else "text/css")
                    self.send_header("X-Content-Type-Options","nosniff");self.end_headers();self.wfile.write(p.read_bytes());return
                if u.path=="/api/readings": response=rows
                elif u.path=="/api/scenario": response=scenario(rows,float(parse_qs(u.query).get("ndvi_delta",["0"])[0]))
                else: self.send_error(404);return
                body=json.dumps(response).encode();self.send_response(200);self.send_header("Content-Type","application/json");self.send_header("X-Content-Type-Options","nosniff");self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(body)
            except ValueError: self.send_error(400,"Invalid scenario")
    return Handler

def main()->None:
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--serve",action="store_true");p.add_argument("--port",type=int,default=8000);args=p.parse_args()
    rows=readings(BASE/"data"/"sensors.csv")
    if args.serve:
        with ThreadingHTTPServer(("127.0.0.1",args.port),handler(rows)) as server:
            print(f"Open http://127.0.0.1:{args.port}");server.serve_forever()
    else: print(json.dumps({"base":scenario(rows),"scenario":scenario(rows,-.1)},indent=2))
if __name__=="__main__": main()
