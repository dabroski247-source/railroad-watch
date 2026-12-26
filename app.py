import os, re, time, threading, sqlite3, smtplib, logging
from email.message import EmailMessage
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin
import requests
from flask import Flask, jsonify, render_template, send_from_directory

BASE=Path(__file__).resolve().parent
DATA=BASE/"data"; DATA.mkdir(exist_ok=True)
DB=DATA/"events.db"; LATEST=DATA/"latest.jpg"
LIST_URL=os.getenv("MDOT_CAMERA_LIST_URL","https://mdotjboss.state.mi.us/MiDrive/camera/list")
POLL=max(60,int(os.getenv("POLL_SECONDS","60")))
ROUTE=os.getenv("CAMERA_ROUTE","Square Lake").lower()
LOCATION=os.getenv("CAMERA_LOCATION","W of Opdyke").lower()
DETECT=os.getenv("DETECTOR_ENABLED","true").lower()=="true"
MODEL=os.getenv("YOLO_MODEL","yolo11n.pt")
SMTP_HOST=os.getenv("SMTP_HOST",""); SMTP_PORT=int(os.getenv("SMTP_PORT","587"))
SMTP_USER=os.getenv("SMTP_USER",""); SMTP_PASSWORD=os.getenv("SMTP_PASSWORD","")
ALERT_TO=os.getenv("ALERT_TO",""); ALERT_FROM=os.getenv("ALERT_FROM","")
COOLDOWN=int(os.getenv("ALERT_COOLDOWN_SECONDS","1800"))
app=Flask(__name__)
logging.basicConfig(level=logging.INFO)
http=requests.Session(); http.headers["User-Agent"]="RailroadWatch/1.0 personal monitoring"
state={"camera_connected":False,"camera_message":"Waiting for first camera check","last_check":None,"last_image":None,"last_detection":None,"detector":"Loading detector","error":None,"running":True}
model=None; last_alert=0; positive_streak=0

def conn():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init_db():
    with conn() as c:
        c.execute("CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,created_at TEXT,kind TEXT,confidence REAL,note TEXT)")
def image_src(fragment):
    if not fragment: return None
    import html
    m=re.search(r"<img[^>]+src=[\"']([^\"']+)[\"']",html.unescape(str(fragment)),re.I)
    return m.group(1).replace("&amp;","&") if m else None
def camera_record():
    r=http.get(LIST_URL,timeout=25); r.raise_for_status(); data=r.json()
    if isinstance(data,dict):
        for k in ("data","cameras","results"):
            if isinstance(data.get(k),list): data=data[k]; break
    if not isinstance(data,list): raise RuntimeError("Unexpected MDOT camera-list format")
    for item in data:
        if isinstance(item,dict) and ROUTE in str(item.get("route","")).lower() and LOCATION in str(item.get("location","")).lower():
            src=image_src(item.get("image"))
            if src: return item,urljoin(LIST_URL,src)
    raise RuntimeError("Square Lake / W of Opdyke camera not found in MDOT camera list")
def load_model():
    global model
    if not DETECT: state["detector"]="Disabled"; return
    try:
        from ultralytics import YOLO
        model=YOLO(MODEL); state["detector"]="Ready ("+MODEL+")"
    except Exception:
        state["detector"]="Unavailable — model could not load"; logging.exception("YOLO initialization failed")
def event(kind,conf,note):
    with conn() as c: c.execute("INSERT INTO events(created_at,kind,confidence,note) VALUES(?,?,?,?)",(datetime.now(timezone.utc).isoformat(),kind,conf,note))
def email_alert(conf):
    global last_alert
    if not (SMTP_HOST and ALERT_TO and ALERT_FROM): logging.info("Email not configured; detection logged only"); return
    msg=EmailMessage(); msg["Subject"]="Possible train detected — Square Lake & Opdyke"; msg["From"]=ALERT_FROM; msg["To"]=ALERT_TO
    msg.set_content(f"Railroad Watch detected a possible train. Confidence: {conf:.0%}. Time: {datetime.now().astimezone().isoformat()}. This may be a false positive.")
    if LATEST.exists(): msg.add_attachment(LATEST.read_bytes(),maintype="image",subtype="jpeg",filename="train-detection.jpg")
    try:
        with smtplib.SMTP(SMTP_HOST,SMTP_PORT,timeout=20) as s:
            s.starttls()
            if SMTP_USER: s.login(SMTP_USER,SMTP_PASSWORD)
            s.send_message(msg)
        last_alert=time.time()
    except Exception: logging.exception("Email delivery failed")
def detect():
    global positive_streak
    if model is None: return
    try:
        results=model.predict(source=str(LATEST),classes=[6],conf=.25,verbose=False)
        conf=max([float(x) for r in results if r.boxes is not None for x in r.boxes.conf.tolist()] or [0])
        if conf>0:
            positive_streak+=1
            if positive_streak>=2:
                event("train",conf,"Possible train found in two consecutive snapshots")
                state["last_detection"]=datetime.now().astimezone().isoformat()
                if time.time()-last_alert>=COOLDOWN: email_alert(conf)
                positive_streak=0
        else: positive_streak=0
    except Exception: logging.exception("Detection failed")
def monitor():
    load_model()
    while True:
        try:
            _,url=camera_record()
            r=http.get(url,timeout=25); r.raise_for_status()
            if not r.headers.get("content-type","").lower().startswith("image/"): raise RuntimeError("Camera URL did not return an image")
            tmp=DATA/"latest.tmp"; tmp.write_bytes(r.content); tmp.replace(LATEST)
            state.update(camera_connected=True,camera_message="MDOT image retrieved",last_check=datetime.now().astimezone().isoformat(),last_image=datetime.now().astimezone().isoformat(),error=None)
            detect()
        except Exception as e:
            state.update(camera_connected=False,camera_message="Camera connection needs attention",last_check=datetime.now().astimezone().isoformat(),error=str(e))
            logging.warning("Camera check failed: %s",e)
        time.sleep(POLL)
@app.route("/")
def home(): return render_template("index.html")
@app.route("/api/status")
def status():
    with conn() as c: row=c.execute("SELECT created_at,kind,confidence,note FROM events ORDER BY id DESC LIMIT 1").fetchone()
    return jsonify({**state,"poll_seconds":POLL,"last_event":dict(row) if row else None,"email_configured":bool(SMTP_HOST and ALERT_TO and ALERT_FROM)})
@app.route("/api/events")
def events():
    with conn() as c: rows=c.execute("SELECT id,created_at,kind,confidence,note FROM events ORDER BY id DESC LIMIT 30").fetchall()
    return jsonify([dict(x) for x in rows])
@app.route("/camera/latest.jpg")
def latest():
    if not LATEST.exists(): return ("No camera image retrieved yet",404)
    return send_from_directory(DATA,"latest.jpg",mimetype="image/jpeg",max_age=0)
if __name__=="__main__":
    init_db(); threading.Thread(target=monitor,daemon=True).start()
    app.run(host="0.0.0.0",port=int(os.getenv("PORT","5000")),debug=False)
