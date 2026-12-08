"""Intercity local MVP: authenticated JSON API and SQLite persistence."""
import argparse
import datetime as dt
import hashlib
import hmac
import json
import math
import os
from pathlib import Path
import re
import secrets
import sqlite3
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

ROOT = Path(__file__).resolve().parent
DB = Path(os.environ.get("INTERCITY_DB", ROOT / "data/intercity.sqlite3"))
LOCK = threading.Lock()
METRICS = {"requests": 0, "duration": 0.0, "errors": 0}
DAY = 86400

class APIError(Exception):
    def __init__(self, message, code=400):
        self.message, self.code = message, code

def require(condition, message, code=400):
    if not condition:
        raise APIError(message, code)

from contextlib import contextmanager

@contextmanager
def connect():
    c = sqlite3.connect(DB, timeout=15, isolation_level=None)
    try:
        c.row_factory = sqlite3.Row
        c.execute('PRAGMA foreign_keys=ON')
        c.execute('PRAGMA busy_timeout=15000')
        with c:
            yield c
    finally:
        c.close()

def init():
    DB.parent.mkdir(parents=True, exist_ok=True)
    with connect() as c:
        c.execute("PRAGMA journal_mode=WAL")
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT NOT NULL,
          phone TEXT UNIQUE NOT NULL, password TEXT NOT NULL, vehicle TEXT DEFAULT '',
          plate TEXT DEFAULT '', driver INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,expires INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS trips(id INTEGER PRIMARY KEY,owner INTEGER NOT NULL REFERENCES users(id),
          origin TEXT NOT NULL,destination TEXT NOT NULL,scope TEXT NOT NULL,depart TEXT NOT NULL,
          seats INTEGER NOT NULL,free_seats INTEGER NOT NULL CHECK(free_seats>=0 AND free_seats<=seats),
          weight REAL NOT NULL,free_weight REAL NOT NULL CHECK(free_weight>=0 AND free_weight<=weight),
          meeting TEXT NOT NULL DEFAULT '',status TEXT NOT NULL DEFAULT 'OPEN');
        CREATE TABLE IF NOT EXISTS requests(id INTEGER PRIMARY KEY,trip INTEGER NOT NULL REFERENCES trips(id),
          requester INTEGER NOT NULL REFERENCES users(id),kind TEXT NOT NULL,quantity REAL NOT NULL,
          note TEXT NOT NULL DEFAULT '',recipient TEXT NOT NULL DEFAULT '',status TEXT NOT NULL DEFAULT 'PENDING',
          code TEXT NOT NULL DEFAULT '', attempts INTEGER DEFAULT 0, rating INTEGER, created TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS notifications(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),
          message TEXT NOT NULL,seen INTEGER DEFAULT 0,created TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS recurring(id INTEGER PRIMARY KEY,owner INTEGER NOT NULL REFERENCES users(id),
          kind TEXT NOT NULL,name TEXT NOT NULL,origin TEXT NOT NULL,destination TEXT NOT NULL,
          quantity REAL NOT NULL,schedule TEXT NOT NULL,active INTEGER DEFAULT 1);
        CREATE INDEX IF NOT EXISTS requests_trip ON requests(trip);
        CREATE INDEX IF NOT EXISTS requests_requester ON requests(requester);
        """)
        # Idempotent migration for databases already created by the earlier MVP.
        if "tracking" not in {r["name"] for r in c.execute("PRAGMA table_info(requests)")}:
            c.execute("ALTER TABLE requests ADD COLUMN tracking TEXT NOT NULL DEFAULT ''")
        for r in c.execute("SELECT id FROM requests WHERE kind='CARGO' AND tracking=''").fetchall():
            c.execute("UPDATE requests SET tracking=? WHERE id=?", (secrets.token_urlsafe(24), r["id"]))
        c.execute("CREATE UNIQUE INDEX IF NOT EXISTS requests_tracking ON requests(tracking) WHERE tracking<>''")

def password_hash(p, salt=None):
    salt = salt or secrets.token_hex(16)
    return salt + ":" + hashlib.pbkdf2_hmac("sha256",p.encode(),bytes.fromhex(salt),310000).hex()

def phone(v):
    require(isinstance(v,str) and re.fullmatch(r"[0-9]{8,15}",v),"Утасны дугаараа зөв оруулна уу.")
    return v

def string(d,k,maxlen=140,required=True):
    s=d.get(k,"")
    require(isinstance(s,str) and len(s.strip())<=maxlen and (not required or bool(s.strip())),k+" талбарыг зөв бөглөнө үү.")
    return s.strip()

def integer(v,minv=0,maxv=20):
    require(type(v) is int and minv<=v<=maxv,"Суудал болон зорчигчийн тоо бүхэл тоо байна.")
    return v

def weight(v,minv=0):
    require(type(v) in (int,float) and 0<=v<=10000 and v>=minv and math.isfinite(v),"Ачааны жин хүчинтэй тоо байна.")
    return float(v)

# When extracted into the course repo, reuse the original reviewed Lab 12 function.
# The bundled unmodified snapshot is used when running independently or in Docker.
import sys
sys.path.insert(0, str(ROOT))
if (ROOT.parent / "lab12" / "booking.py").is_file():
    sys.path.insert(0, str(ROOT.parent))
    from lab12.booking import request_allowed
    from lab6.booking import booking_allowed
else:
    from policy import request_allowed
    from seat_policy import booking_allowed

def row(c,q,params=()):
    return c.execute(q,params).fetchone()

def rows(c,q,params=()):
    return [dict(x) for x in c.execute(q,params)]

def notify(c,uid,message):
    c.execute("INSERT INTO notifications(user_id,message) VALUES (?,?)",(uid,message))

def public_user(u):
    return {k:u[k] for k in ("id","name","phone","driver","vehicle","plate")}

def create_session(c,uid):
    token=secrets.token_urlsafe(32)
    c.execute("DELETE FROM sessions WHERE expires<?",(int(time.time()),))
    c.execute("INSERT INTO sessions VALUES (?,?,?)",(hashlib.sha256(token.encode()).hexdigest(),uid,int(time.time())+7*DAY))
    return token

TRIP_SELECT = """SELECT t.*,u.name AS driver_name,u.vehicle,u.plate,
  (SELECT ROUND(AVG(r.rating),1) FROM requests r JOIN trips tr ON tr.id=r.trip WHERE tr.owner=t.owner AND r.rating IS NOT NULL) AS rating
  FROM trips t JOIN users u ON t.owner=u.id"""
REQ_SELECT = """SELECT r.id,r.trip,r.requester,r.kind,r.quantity,r.note,r.recipient,r.status,r.rating,r.created,
  t.origin,t.destination,t.depart,t.owner,t.status AS trip_status,u.name AS requester_name,d.name AS driver_name
  FROM requests r JOIN trips t ON t.id=r.trip JOIN users u ON u.id=r.requester JOIN users d ON d.id=t.owner"""

def trip_fields(d):
    scope=d.get("scope")
    require(scope in ("INTERCITY","CITY"),"Хотын төрлөө сонгоно уу.")
    origin=string(d,"origin"); destination=string(d,"destination")
    require(origin.casefold()!=destination.casefold(),"Чиглэлийн эхлэл, төгсгөл өөр байна.")
    depart=string(d,"depart")
    try:
        parsed=dt.datetime.fromisoformat(depart)
        require(parsed.tzinfo is None, "Орон нутгийн цаг оруулна уу.")
        depart=parsed.isoformat(timespec="minutes")
    except ValueError:
        raise APIError("Өдөр, цагаа зөв оруулна уу.")
    seats=integer(d.get("seats",0))
    load=round(weight(d.get("weight",0)),6)
    require(seats>0 or load>0,"Суудал эсвэл даац нэмнэ үү.")
    return origin,destination,scope,depart,seats,load,string(d,"meeting",250,False)

def release(c,r):
    if r["kind"]=="PASSENGER":
        c.execute("UPDATE trips SET free_seats=free_seats+? WHERE id=?",(int(r["quantity"]),r["trip"]))
    else:
        c.execute("UPDATE trips SET free_weight=MIN(weight,ROUND(free_weight+?,6)) WHERE id=?",(r["quantity"],r["trip"]))

def dispatch(c,method,path,query,d,u,token):
    uid=u["id"] if u else None
    if method=="GET" and path=="/api/me":
        return {"user":public_user(u) if u else None},None
    if method=="POST" and path in ("/api/register","/api/login"):
        p=phone(d.get("phone"))
        pw=d.get("password")
        require(isinstance(pw,str) and 8<=len(pw)<=128,"Нууц үг 8–128 тэмдэгт байна.")
        if path.endswith("register"):
            name=string(d,"name",80)
            try:
                uid=c.execute("INSERT INTO users(name,phone,password) VALUES (?,?,?)",(name,p,password_hash(pw))).lastrowid
            except sqlite3.IntegrityError:
                raise APIError("Энэ дугаар бүртгэлтэй.",409)
            u=row(c,"SELECT * FROM users WHERE id=?",(uid,))
        else:
            u=row(c,"SELECT * FROM users WHERE phone=?",(p,))
            require(u and hmac.compare_digest(u["password"],password_hash(pw,u["password"].split(":")[0])),"Утас эсвэл нууц үг буруу.",401)
        return {"user":public_user(u)},create_session(c,u["id"])
    # A recipient uses an unguessable share token, not an unverified phone identity.
    if path=="/api/tracking" and method in ("GET","POST"):
        shared = query.get("token",[""])[0] if method=="GET" else d.get("token","")
        require(isinstance(shared,str) and re.fullmatch(r"[A-Za-z0-9_-]{32}",shared),"Хүргэлт олдсонгүй.",404)
        r=row(c,"SELECT r.*,t.origin,t.destination,t.depart,t.owner FROM requests r JOIN trips t ON t.id=r.trip WHERE r.kind='CARGO' AND r.tracking=?",(shared,))
        require(r,"Хүргэлт олдсонгүй.",404)
        if method=="POST":
            require(r["status"]=="ARRIVED","Ачаа очоогүй эсвэл аль хэдийн хүлээлгэн өгсөн.",409)
            require(r["attempts"]<5,"Оролдлогын хязгаарт хүрсэн. Илгээгч шинэ код үүсгэнэ үү.",409)
            supplied=d.get("code","")
            if not isinstance(supplied,str) or not hmac.compare_digest(r["code"],supplied):
                c.execute("UPDATE requests SET attempts=attempts+1 WHERE id=?",(r["id"],))
                return {"error":"Баталгаажуулах код буруу.","wrong_code":True},None
            c.execute("UPDATE requests SET status='DELIVERED' WHERE id=?",(r["id"],))
            notify(c,r["requester"],"Хүлээн авагч ачааг баталгаажууллаа.")
            notify(c,r["owner"],"Хүргэлт баталгаажлаа.")
            return {"ok":True},None
        return {"delivery":{k:r[k] for k in ("id","origin","destination","depart","status","kind","quantity")}},None
    require(uid,"Эхлээд нэвтэрнэ үү.",401)
    if method=="POST" and path=="/api/logout":
        c.execute("DELETE FROM sessions WHERE token=?",(hashlib.sha256(token.encode()).hexdigest(),))
        return {"ok":True},""
    if method=="POST" and path=="/api/profile":
        c.execute("UPDATE users SET name=? WHERE id=?",(string(d,"name",80),uid))
        return {"user":public_user(row(c,"SELECT * FROM users WHERE id=?",(uid,)))},None
    if method=="POST" and path=="/api/driver":
        c.execute("UPDATE users SET driver=1,vehicle=?,plate=? WHERE id=?",(string(d,"vehicle",80),string(d,"plate",20),uid))
        return {"user":public_user(row(c,"SELECT * FROM users WHERE id=?",(uid,)))},None
    if method=="GET" and path=="/api/trips":
        conditions=["t.status='OPEN'","t.owner<>?"]; params=[uid]
        for k in ("scope",):
            val=query.get(k,[""])[0].strip()
            if val:
                conditions.append("LOWER(t."+k+")=LOWER(?)");params.append(val)
        kind=query.get("kind",["PASSENGER"])[0]
        require(kind in ("PASSENGER","CARGO"),"Хүсэлтийн төрөл буруу.")
        try: amount=float(query.get("quantity",["1"])[0])
        except ValueError: raise APIError("Тоо буруу.")
        require(math.isfinite(amount) and 0<amount<=10000 and (kind=="CARGO" or amount.is_integer()),"Тоо буруу.")
        conditions.append(("t.free_seats" if kind=="PASSENGER" else "t.free_weight")+">=?");params.append(amount)
        date=query.get("date",[""])[0]
        if date: conditions.append("substr(t.depart,1,10)=?");params.append(date)
        # Unicode case-fold after SQL (SQLite LOWER only folds ASCII).
        origin=query.get("origin",[""])[0].strip().casefold();dest=query.get("destination",[""])[0].strip().casefold()
        return {"trips":[t for t in rows(c,TRIP_SELECT+" WHERE "+" AND ".join(conditions)+" ORDER BY t.depart",params) if (not origin or t["origin"].casefold()==origin) and (not dest or t["destination"].casefold()==dest)]},None
    if method=="GET" and path=="/api/my-trips":
        return {"trips":rows(c,TRIP_SELECT+" WHERE t.owner=? ORDER BY t.id DESC",(uid,))},None
    m=re.fullmatch(r"/api/trips/(\d+)",path)
    if method=="GET" and m:
        t=row(c,TRIP_SELECT+" WHERE t.id=?",(int(m[1]),))
        require(t,"Аялал олдсонгүй.",404)
        return {"trip":dict(t)},None
    if method=="POST" and path=="/api/trips":
        require(u["driver"],"Жолоочийн мэдээллээ бүртгүүлнэ үү.",403)
        o,de,sc,dep,s,w,meet=trip_fields(d)
        tid=c.execute("INSERT INTO trips(owner,origin,destination,scope,depart,seats,free_seats,weight,free_weight,meeting) VALUES (?,?,?,?,?,?,?,?,?,?)",(uid,o,de,sc,dep,s,s,w,w,meet)).lastrowid
        return {"id":tid},None
    m=re.fullmatch(r"/api/trips/(\d+)/action",path)
    if method=="POST" and m:
        t=row(c,"SELECT * FROM trips WHERE id=?",(int(m[1]),))
        require(t and t["owner"]==uid,"Зөвшөөрөлгүй.",403)
        action=d.get("action"); tid=t["id"]
        if action=="edit":
            require(t["status"]=="OPEN" and not row(c,"SELECT id FROM requests WHERE trip=? AND status IN ('PENDING','CONFIRMED','CANCEL_REQUESTED')",(tid,)),"Идэвхтэй хүсэлттэй аяллыг засах боломжгүй.",409)
            o,de,sc,dep,s,w,meet=trip_fields(d)
            c.execute("UPDATE trips SET origin=?,destination=?,scope=?,depart=?,seats=?,free_seats=?,weight=?,free_weight=?,meeting=? WHERE id=?",(o,de,sc,dep,s,s,w,w,meet,tid))
        elif action=="cancel":
            require(t["status"]=="OPEN","Зөвхөн нээлттэй аяллыг цуцална.",409)
            require(not row(c,"SELECT id FROM requests WHERE trip=? AND status='PICKED_UP'",(tid,)),"Ачаа хүлээн авсан аяллыг шууд цуцлах боломжгүй.",409)
            for r in c.execute("SELECT * FROM requests WHERE trip=? AND status IN ('PENDING','CONFIRMED','CANCEL_REQUESTED')",(tid,)).fetchall():
                release(c,r);notify(c,r["requester"],"Жолооч аяллаа цуцаллаа.")
                c.execute("UPDATE requests SET status='CANCELLED' WHERE id=?",(r["id"],))
            c.execute("UPDATE trips SET status='CANCELLED' WHERE id=?",(tid,))
        elif action=="start":
            require(t["status"]=="OPEN","Аялал эхлэх боломжгүй.",409)
            require(not row(c,"SELECT id FROM requests WHERE trip=? AND status IN ('PENDING','CANCEL_REQUESTED')",(tid,)),"Хүлээгдэж буй хүсэлтүүдийг эхлээд шийднэ үү.",409)
            require(not row(c,"SELECT id FROM requests WHERE trip=? AND kind='CARGO' AND status='CONFIRMED'",(tid,)),"Баталгаажсан ачааг эхлээд хүлээн авна уу.",409)
            c.execute("UPDATE trips SET status='IN_PROGRESS' WHERE id=?",(tid,))
            for r in c.execute("SELECT * FROM requests WHERE trip=? AND status IN ('CONFIRMED','PICKED_UP')",(tid,)).fetchall():
                c.execute("UPDATE requests SET status='IN_TRANSIT' WHERE id=?",(r["id"],))
                notify(c,r["requester"],"Аялал эхэлж, замд гарлаа.")
        elif action=="finish":
            require(t["status"]=="IN_PROGRESS","Аялал эхлээгүй байна.",409)
            for r in c.execute("SELECT * FROM requests WHERE trip=? AND status='IN_TRANSIT'",(tid,)).fetchall():
                ns="COMPLETED" if r["kind"]=="PASSENGER" else "ARRIVED"
                c.execute("UPDATE requests SET status=? WHERE id=?",(ns,r["id"]))
                notify(c,r["requester"],"Аялал очих цэгт хүрлээ.")
            c.execute("UPDATE trips SET status='COMPLETED' WHERE id=?",(tid,))
        else: raise APIError("Үйлдэл буруу.")
        return {"ok":True},None
    if method=="POST" and path=="/api/requests":
        tid=integer(d.get("trip"),1,2**63-1)
        t=row(c,"SELECT * FROM trips WHERE id=?",(tid,))
        require(t and t["owner"]!=uid,"Аялал олдсонгүй эсвэл өөрийн аялал байна.",404)
        kind=d.get("kind")
        require(kind in ("PASSENGER","CARGO"),"Үйлчилгээний төрөл буруу.")
        q=integer(d.get("quantity"),1,20) if kind=="PASSENGER" else round(weight(d.get("quantity"),0.001),6)
        matched=(string(d,"origin").casefold()==t["origin"].casefold() and string(d,"destination").casefold()==t["destination"].casefold())
        if kind=="PASSENGER":
            require(booking_allowed(q,t["free_seats"],t["status"]),"Суудлын тоо эсвэл аяллын төлөв тохирохгүй.",409)
        require(request_allowed(kind,t["status"],matched,t["free_seats"],q if kind=="PASSENGER" else 0,t["free_weight"],q if kind=="CARGO" else 0),"Чиглэл, төлөв эсвэл сул суудал/даац тохирохгүй.",409)
        require(not row(c,"SELECT id FROM requests WHERE trip=? AND requester=? AND kind=? AND status NOT IN ('CANCELLED','REJECTED','COMPLETED','DELIVERED')",(tid,uid,kind)),"Та энэ аялалд идэвхтэй хүсэлттэй.",409)
        note=string(d,"note",500,kind=="CARGO")
        recipient=phone(d.get("recipient")) if kind=="CARGO" else ""
        if kind=="PASSENGER": c.execute("UPDATE trips SET free_seats=free_seats-? WHERE id=?",(q,tid))
        else: c.execute("UPDATE trips SET free_weight=ROUND(free_weight-?,6) WHERE id=?",(q,tid))
        code=f"{secrets.randbelow(1000000):06d}" if kind=="CARGO" else ""
        rid=c.execute("INSERT INTO requests(trip,requester,kind,quantity,note,recipient,code,tracking) VALUES (?,?,?,?,?,?,?,?)",(tid,uid,kind,q,note,recipient,code,secrets.token_urlsafe(24) if kind=="CARGO" else "")).lastrowid
        notify(c,t["owner"],"Шинэ дайгдах хүсэлт ирлээ.")
        return {"id":rid},None
    if method=="GET" and path=="/api/requests":
        received=query.get("mode",["sent"])[0]=="received"
        result=rows(c,REQ_SELECT+(" WHERE t.owner=?" if received else " WHERE r.requester=?")+" ORDER BY r.id DESC",(uid,))
        if not received:
            for r in result:
                if r["kind"]=="CARGO":
                    r["tracking"]=row(c,"SELECT tracking FROM requests WHERE id=?",(r["id"],))[0]
                if r["kind"]=="CARGO" and r["status"] in ("CONFIRMED","PICKED_UP","IN_TRANSIT","ARRIVED"):
                    r["code"]=row(c,"SELECT code FROM requests WHERE id=?",(r["id"],))[0]
        return {"requests":result},None
    m=re.fullmatch(r"/api/requests/(\d+)/action",path)
    if method=="POST" and m:
        r=row(c,"SELECT r.*,t.owner,t.status AS trip_status FROM requests r JOIN trips t ON t.id=r.trip WHERE r.id=?",(int(m[1]),))
        require(r and uid in (r["owner"],r["requester"]),"Зөвшөөрөлгүй.",403)
        driver=uid==r["owner"]; action=d.get("action"); old=r["status"]; new=None
        if driver and old=="PENDING" and action in ("accept","reject"):
            require(r["trip_status"]=="OPEN","Аялал хаагдсан.",409)
            new="CONFIRMED" if action=="accept" else "REJECTED"
        elif not driver and action=="cancel" and old in ("PENDING","CONFIRMED"):
            new="CANCEL_REQUESTED" if old=="CONFIRMED" and r["kind"]=="PASSENGER" else "CANCELLED"
        elif driver and old=="CANCEL_REQUESTED" and action in ("accept_cancel","reject_cancel"):
            new="CANCELLED" if action=="accept_cancel" else "CONFIRMED"
        elif driver and r["kind"]=="CARGO" and old=="CONFIRMED" and action=="pickup":
            require(r["trip_status"]=="OPEN","Аялал эхэлсэн.",409);new="PICKED_UP"
        elif driver and r["kind"]=="CARGO" and old=="ARRIVED" and action=="deliver":
            require(r["attempts"]<5,"Кодын оролдлогын хязгаарт хүрсэн. Илгээгч шинэ код үүсгэнэ үү.",409)
            supplied=d.get("code","")
            if not isinstance(supplied,str) or not hmac.compare_digest(r["code"],supplied):
                c.execute("UPDATE requests SET attempts=attempts+1 WHERE id=?",(r["id"],))
                return {"error":"Баталгаажуулах код буруу.","wrong_code":True},None
            new="DELIVERED"
        elif not driver and r["kind"]=="CARGO" and old=="ARRIVED" and action=="reset_code":
            c.execute("UPDATE requests SET code=?,attempts=0 WHERE id=?",(f"{secrets.randbelow(1000000):06d}",r["id"]))
            return {"ok":True},None
        elif not driver and old in ("COMPLETED","DELIVERED") and action=="rate":
            rating=integer(d.get("rating"),1,5)
            require(r["rating"] is None,"Та аль хэдийн үнэлгээ өгсөн.",409)
            c.execute("UPDATE requests SET rating=? WHERE id=?",(rating,r["id"]))
            return {"ok":True},None
        require(new,"Энэ төлөвт үйлдэл боломжгүй.",409)
        if new in ("CANCELLED","REJECTED"): release(c,r)
        c.execute("UPDATE requests SET status=? WHERE id=?",(new,r["id"]))
        notify(c,r["requester"] if driver else r["owner"],"Хүсэлт #"+str(r["id"])+": "+new)
        return {"ok":True},None
    if method=="GET" and path=="/api/notifications":
        return {"notifications":rows(c,"SELECT * FROM notifications WHERE user_id=? ORDER BY id DESC LIMIT 100",(uid,))},None
    if method=="POST" and path=="/api/notifications/read":
        c.execute("UPDATE notifications SET seen=1 WHERE user_id=?",(uid,));return {"ok":True},None
    if method=="GET" and path=="/api/recurring":
        return {"recurring":rows(c,"SELECT * FROM recurring WHERE owner=? ORDER BY id DESC",(uid,))},None
    if method=="POST" and path=="/api/recurring":
        kind=d.get("kind");require(kind in ("PASSENGER","CARGO"),"Төрөл буруу.")
        q=integer(d.get("quantity"),1,20) if kind=="PASSENGER" else weight(d.get("quantity"),0.001)
        fields=(kind,string(d,"name"),string(d,"origin"),string(d,"destination"),q,string(d,"schedule"))
        require(fields[2].casefold()!=fields[3].casefold(),"Чиглэлүүд өөр байна.")
        c.execute("INSERT INTO recurring(owner,kind,name,origin,destination,quantity,schedule) VALUES (?,?,?,?,?,?,?)",(uid,*fields))
        return {"ok":True},None
    m=re.fullmatch(r"/api/recurring/(\d+)/toggle",path)
    if method=="POST" and m:
        require(c.execute("UPDATE recurring SET active=1-active WHERE id=? AND owner=?",(int(m[1]),uid)).rowcount,"Олдсонгүй.",404)
        return {"ok":True},None
    raise APIError("Хуудас олдсонгүй.",404)

def demo():
    with connect() as c:
        c.execute("BEGIN IMMEDIATE")
        for n,p,dr in [("Б. Номин","99000001",0),("О. Бат","99000002",1)]:
            c.execute("INSERT OR IGNORE INTO users(name,phone,password,driver,vehicle,plate) VALUES (?,?,?,?,?,?)",(n,p,password_hash("Demo1234"),dr,"Toyota Prius" if dr else "","1234 УБА" if dr else ""))
        uid=row(c,"SELECT id FROM users WHERE phone='99000002'")[0]
        if not row(c,"SELECT id FROM trips WHERE owner=?",(uid,)):
            nextday=(dt.date.today()+dt.timedelta(days=1)).isoformat()
            for o,d,s,seats,w,h in [("Улаанбаатар","Дархан","INTERCITY",3,30,"08:00"),("Улаанбаатар","Эрдэнэт","INTERCITY",2,15,"10:00"),("Сүхбаатарын талбай","Баянзүрх","CITY",3,10,"09:00")]:
                c.execute("INSERT INTO trips(owner,origin,destination,scope,depart,seats,free_seats,weight,free_weight,meeting) VALUES (?,?,?,?,?,?,?,?,?,?)",(uid,o,d,s,nextday+"T"+h,seats,seats,w,w,o))
        c.commit()

class Handler(BaseHTTPRequestHandler):
    server_version="Intercity/1.0"
    def log_message(self,fmt,*args):
        message = re.sub(r"(token=)[^&\s]+", r"\1[REDACTED]", fmt % args)
        print("%s %s"%(self.log_date_time_string(),message),flush=True)
    def send(self,status,content,mime,token=None):
        self.send_response(status)
        self.send_header("Content-Type",mime)
        self.send_header("Content-Length",str(len(content)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("Content-Security-Policy","default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'")
        if token is not None:
            self.send_header("Set-Cookie","intercity="+token+"; Path=/; HttpOnly; SameSite=Strict; Max-Age="+str(7*DAY if token else 0))
        self.end_headers()
        self.wfile.write(content)
    def do_GET(self): self.handle_request("GET")
    def do_POST(self): self.handle_request("POST")
    def handle_request(self,method):
        start=time.monotonic();status=200
        try:
            url=urlsplit(self.path); path=url.path
            if method=="GET" and path=="/health":
                with connect() as c: c.execute("SELECT 1")
                self.send(200,b'{"status":"ok","service":"intercity"}',"application/json");return
            if method=="GET" and path=="/metrics":
                with LOCK: m=METRICS.copy()
                body=f"# TYPE http_requests_total counter\nhttp_requests_total {m['requests']}\n# TYPE http_request_duration_seconds_sum counter\nhttp_request_duration_seconds_sum {m['duration']}\n# TYPE http_request_duration_seconds_count counter\nhttp_request_duration_seconds_count {m['requests']}\n# TYPE http_errors_total counter\nhttp_errors_total {m['errors']}\n"
                self.send(200,body.encode(),"text/plain; charset=utf-8");return
            if method=="GET" and path in ("/","/app.js","/art.js"):
                name="index.html" if path=="/" else path[1:]
                self.send(200,(ROOT/"static"/name).read_bytes(),"text/html; charset=utf-8" if name.endswith(".html") else "text/javascript; charset=utf-8");return
            require(path.startswith("/api/"),"Олдсонгүй.",404)
            data={}
            if method=="POST":
                require(self.headers.get("X-Intercity")=="1","Хүсэлт зөвшөөрөгдөөгүй.",403)
                require(self.headers.get("Content-Type","").split(";")[0]=="application/json","JSON шаардлагатай.",415)
                try:
                    length=int(self.headers.get("Content-Length","0"))
                    require(0<length<=65536,"Хүсэлт хэт том.",413)
                    data=json.loads(self.rfile.read(length)); require(isinstance(data,dict),"JSON объект шаардлагатай.")
                except (ValueError,UnicodeError):
                    raise APIError("JSON буруу.")
            token=""
            for part in self.headers.get("Cookie","").split(";"):
                if part.strip().startswith("intercity="): token=part.strip().split("=",1)[1]
            with connect() as c:
                if method=="POST": c.execute("BEGIN IMMEDIATE")
                u=row(c,"SELECT u.* FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token=? AND s.expires>?",(hashlib.sha256(token.encode()).hexdigest(),int(time.time()))) if token else None
                result,new_token=dispatch(c,method,path,parse_qs(url.query),data,u,token)
                c.commit()
            status=400 if result.get("wrong_code") else 200
            self.send(status,json.dumps(result,ensure_ascii=False).encode(),"application/json; charset=utf-8",new_token)
        except APIError as e:
            status=e.code;self.send(status,json.dumps({"error":e.message},ensure_ascii=False).encode(),"application/json; charset=utf-8")
        except (BrokenPipeError,ConnectionResetError): return
        except Exception as e:
            print(repr(e),flush=True);status=500
            self.send(status,b'{"error":"Internal server error"}',"application/json")
        finally:
            if self.path!="/metrics":
                with LOCK:
                    METRICS["requests"]+=1;METRICS["duration"]+=time.monotonic()-start;METRICS["errors"]+=int(status>=500)

def main():
    p=argparse.ArgumentParser();p.add_argument("--host",default="127.0.0.1");p.add_argument("--port",type=int,default=8080);p.add_argument("--demo",action="store_true")
    a=p.parse_args();init()
    if a.demo or os.environ.get("SEED_DEMO")=="1": demo()
    print(f"Intercity http://{a.host}:{a.port}",flush=True)
    ThreadingHTTPServer((a.host,a.port),Handler).serve_forever()

if __name__=="__main__": main()
