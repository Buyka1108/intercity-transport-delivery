"""End-to-end HTTP tests: real server, cookies, transactions, SQLite."""
import concurrent.futures
import importlib.util
import json
from pathlib import Path
import tempfile
import threading
import unittest
from urllib.request import Request, build_opener, HTTPCookieProcessor
from urllib.error import HTTPError
from http.cookiejar import CookieJar

spec=importlib.util.spec_from_file_location("intercity_server",Path(__file__).resolve().parents[1]/"server.py")
app=importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)

class Client:
    def __init__(self,base):
        self.base=base
        self.opener=build_opener(HTTPCookieProcessor(CookieJar()))
    def call(self,path,data=None,status=200):
        req=Request(self.base+path,data=None if data is None else json.dumps(data).encode(),headers={"Content-Type":"application/json","X-Intercity":"1"})
        try:
            with self.opener.open(req,timeout=10) as r: code=r.status;out=json.load(r)
        except HTTPError as e: code=e.code;out=json.load(e)
        if code!=status: raise AssertionError((path,status,code,out))
        return out

class Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        app.DB=Path(cls.temp.name)/"test.sqlite3"
        app.init()
        cls.server=app.ThreadingHTTPServer(("127.0.0.1",0),app.Handler)
        cls.worker=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.worker.start()
        cls.base="http://127.0.0.1:"+str(cls.server.server_port)
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.worker.join();cls.temp.cleanup()
    def setUp(self):
        self.a=Client(self.base);self.b=Client(self.base);self.c=Client(self.base)
        with app.connect() as db:
            for table in ("notifications","recurring","requests","trips","sessions","users"):db.execute("DELETE FROM "+table)
        for i,c in enumerate((self.a,self.b,self.c),1):c.call("/api/register",{"name":f"User {i}","phone":f"9900000{i}","password":"Test12345"})
        self.b.call("/api/driver",{"vehicle":"Prius","plate":"1234 УБА"})
    def trip(self,seats=2,weight=20):
        return self.b.call("/api/trips",{"origin":"Улаанбаатар","destination":"Дархан","scope":"INTERCITY","depart":"2030-01-01T08:00","seats":seats,"weight":weight,"meeting":"Төв"})["id"]
    def request(self,c,t,kind="PASSENGER",quantity=1,status=200,**kw):
        return c.call("/api/requests",{"trip":t,"kind":kind,"quantity":quantity,"origin":"Улаанбаатар","destination":"Дархан","note":"Бараа" if kind=="CARGO" else "","recipient":"99112233" if kind=="CARGO" else "",**kw},status)
    def action(self,c,r,a,status=200,**kw):
        return c.call(f"/api/requests/{r}/action",{"action":a,**kw},status)
    def tripaction(self,t,a,status=200):
        return self.b.call(f"/api/trips/{t}/action",{"action":a},status)
    def gettrip(self,t): return self.a.call(f"/api/trips/{t}")["trip"]
    def test_login_session_and_profile(self):
        self.a.call("/api/logout",{})
        self.a.call("/api/my-trips",status=401)
        self.a.call("/api/login",{"phone":"99000001","password":"wrong123"},401)
        self.a.call("/api/login",{"phone":"99000001","password":"Test12345"})
        self.assertEqual(self.a.call("/api/profile",{"name":"Номин"})["user"]["name"],"Номин")
    def test_search_unicode_and_capacity(self):
        t=self.trip()
        from urllib.parse import urlencode
        q=urlencode({"origin":"улаанбаатар","destination":"дархан","kind":"PASSENGER","quantity":2})
        self.assertEqual(self.a.call("/api/trips?"+q)["trips"][0]["id"],t)
        self.assertEqual(self.a.call("/api/trips?kind=PASSENGER&quantity=3")["trips"],[])
    def test_passenger_lifecycle(self):
        t=self.trip(); r=self.request(self.a,t)["id"]
        self.assertEqual(self.gettrip(t)["free_seats"],1)
        self.tripaction(t,"start",409)
        self.action(self.c,r,"accept",403)
        self.action(self.b,r,"accept")
        self.action(self.a,r,"cancel")
        self.action(self.b,r,"reject_cancel")
        self.tripaction(t,"start");self.tripaction(t,"finish")
        self.assertEqual(self.a.call("/api/requests")["requests"][0]["status"],"COMPLETED")
        self.action(self.a,r,"rate",rating=5)
        self.assertEqual(self.gettrip(t)["rating"],5)
    def test_rejection_and_cancellation_restore_capacity(self):
        t=self.trip();r=self.request(self.a,t,quantity=2)["id"]
        self.action(self.b,r,"reject")
        self.assertEqual(self.gettrip(t)["free_seats"],2)
        r=self.request(self.a,t,quantity=2)["id"];self.action(self.b,r,"accept");self.action(self.a,r,"cancel");self.action(self.b,r,"accept_cancel")
        self.assertEqual(self.gettrip(t)["free_seats"],2)
        r=self.request(self.a,t)["id"];self.tripaction(t,"cancel")
        self.assertEqual(self.gettrip(t)["free_seats"],2)
        self.assertEqual(self.a.call("/api/requests")["requests"][0]["status"],"CANCELLED")
    def test_cargo_delivery_code(self):
        t=self.trip(0,20);r=self.request(self.a,t,"CARGO",12.5)["id"]
        self.assertEqual(self.gettrip(t)["free_weight"],7.5)
        self.action(self.b,r,"accept")
        self.assertNotIn("code",self.b.call("/api/requests?mode=received")["requests"][0])
        self.action(self.b,r,"pickup");self.tripaction(t,"cancel",409)
        self.tripaction(t,"start");self.tripaction(t,"finish")
        code=self.a.call("/api/requests")["requests"][0]["code"]
        for _ in range(5):self.action(self.b,r,"deliver",400,code="xxxxxx")
        self.action(self.b,r,"deliver",409,code=code)
        self.action(self.a,r,"reset_code")
        code=self.a.call("/api/requests")["requests"][0]["code"]
        self.action(self.b,r,"deliver",code=code)
        self.assertEqual(self.a.call("/api/requests")["requests"][0]["status"],"DELIVERED")
    def test_wrong_route_and_bad_inputs(self):
        t=self.trip()
        self.request(self.a,t,quantity=True,status=400)
        self.request(self.a,t,quantity=1.5,status=400)
        self.request(self.a,t,quantity=3,status=409)
        self.request(self.a,t,quantity=1,status=409,destination="Эрдэнэт")
        self.request(self.a,t,"CARGO",quantity=float("inf"),status=400)
        self.request(self.a,t,"CARGO",quantity=-1,status=400)
    def test_concurrent_last_seat(self):
        t=self.trip(1)
        def reserve(c):
            try: self.request(c,t);return True
            except AssertionError as e:
                self.assertEqual(e.args[0][2],409);return False
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            results=list(pool.map(reserve,(self.a,self.c)))
        self.assertEqual(sum(results),1)
        self.assertEqual(self.gettrip(t)["free_seats"],0)
    def test_notifications_recurring(self):
        t=self.trip();self.request(self.a,t)
        self.assertEqual(self.b.call("/api/notifications")["notifications"][0]["seen"],0)
        self.b.call("/api/notifications/read",{})
        self.assertEqual(self.b.call("/api/notifications")["notifications"][0]["seen"],1)
        self.a.call("/api/recurring",{"kind":"PASSENGER","name":"Ажил","origin":"УБ","destination":"Дархан","quantity":1,"schedule":"Мягмар 08:00"})
        rec=self.a.call("/api/recurring")["recurring"][0]
        self.c.call(f"/api/recurring/{rec['id']}/toggle",{},404)
        self.a.call(f"/api/recurring/{rec['id']}/toggle",{})
        self.assertEqual(self.a.call("/api/recurring")["recurring"][0]["active"],0)
    def test_recipient_tracking(self):
        t=self.trip(0,20)
        r=self.request(self.a,t,"CARGO",5)["id"]
        guest=Client(self.base)
        self.action(self.b,r,"accept")
        sent=self.a.call("/api/requests")["requests"][0]
        token=sent["tracking"]
        self.assertNotIn("tracking",self.b.call("/api/requests?mode=received")["requests"][0])
        self.assertEqual(guest.call("/api/tracking?token="+token)["delivery"]["status"],"CONFIRMED")
        self.assertNotIn("code",guest.call("/api/tracking?token="+token)["delivery"])
        guest.call("/api/tracking",{"token":token,"code":sent["code"]},409)
        guest.call("/api/tracking?token="+"a"*32,status=404)
        self.action(self.b,r,"pickup");self.tripaction(t,"start");self.tripaction(t,"finish")
        guest.call("/api/tracking",{"token":token,"code":"wrong!"},400)
        guest.call("/api/tracking",{"token":token,"code":sent["code"]})
        self.assertEqual(self.a.call("/api/requests")["requests"][0]["status"],"DELIVERED")
        guest.call("/api/tracking",{"token":token,"code":sent["code"]},409)
    def test_health_static_and_monitoring(self):
        from urllib.request import urlopen
        self.assertEqual(self.a.call("/health")["status"],"ok")
        with urlopen(self.base+"/") as r:
            self.assertIn(b'/app.js',r.read())
        with urlopen(self.base+"/metrics") as r:
            body=r.read().decode()
        self.assertIn("http_requests_total",body)
        self.assertIn("http_request_duration_seconds_sum",body)
    def test_passenger_uses_lab6_gate(self):
        from unittest.mock import patch
        t=self.trip()
        with patch.object(app,"booking_allowed",return_value=False) as gate:
            self.request(self.a,t,status=409)
            gate.assert_called_once_with(1,2,"OPEN")
        self.assertEqual(self.gettrip(t)["free_seats"],2)
    def test_concurrent_cargo_capacity(self):
        t=self.trip(0,5)
        def reserve(client):
            try:
                self.request(client,t,"CARGO",4)
                return 1
            except AssertionError as e:
                self.assertEqual(e.args[0][2],409)
                return 0
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            self.assertEqual(sum(pool.map(reserve,(self.a,self.c))),1)
        self.assertEqual(self.gettrip(t)["free_weight"],1)

    def test_policy(self):
        self.assertTrue(app.request_allowed("PASSENGER","OPEN",True,3,2))
        self.assertFalse(app.request_allowed("PASSENGER","OPEN",1,3,2))
        self.assertFalse(app.request_allowed("PASSENGER","OPEN",True,3,True))
        self.assertTrue(app.request_allowed("CARGO","OPEN",True,0,0,20,12.5))
        self.assertFalse(app.request_allowed("CARGO","OPEN",True,0,0,float("inf"),5))
        self.assertFalse(app.request_allowed("PASSENGER","CLOSED",True,3,1))

if __name__=="__main__": unittest.main()
