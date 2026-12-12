# Created and owned by Shoukhin.
import unittest,tempfile,json,threading
from pathlib import Path
from unittest.mock import patch
import core
P=Path(__file__).parent
class Tests(unittest.TestCase):
    def setUp(self):self.src=core.FixtureSource(P/"example-fixture.json",core.PATHS)
    def test_summary_1(self):self.assertEqual(core.version(self.src)["version"],"demo")
    def test_summary_2(self):self.assertEqual(core.installed(self.src)["models"][0]["size_bytes"],1000)
    def test_summary_3(self):self.assertEqual(core.running(self.src)["models"][0]["size_vram_bytes"],500)
    def test_summary_4(self):self.assertNotIn("digest",core.installed(self.src)["models"][0])
    def test_bad_response(self):self.src.data[core.PATHS[1]]={"models":[{"name":"demo","size":-1}]};self.assertRaises(ValueError,core.installed,self.src)
    def test_unknown_method(self):
        with self.assertRaises(ValueError):self.src.get("not-allowed")
    def test_bad_fixture(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"data.json";p.write_text("{}")
            with self.assertRaises(ValueError):core.FixtureSource(p,core.PATHS)
    def test_transport_policy(self):
        for value in ("http"+"://example.test","https"+"://user:pass@example.test","https"+"://example.test/path","https"+"://example.test?query=1"):
            with self.assertRaises(ValueError):core.parse_origin(value)
        self.assertEqual(core.parse_origin("https"+"://example.test"),("https","example.test",443))
        with self.assertRaises(ValueError):core.parse_origin("http"+"://127.0.0.1",True)
    def test_real_http_fixture(self):
        from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
        path=core.PATHS[0];payload=json.dumps(self.src.data[path]).encode("utf-8")
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*a):pass
            def do_GET(self):
                if self.path!=path or self.headers.get("Authorization")!="Bearer synthetic-test":
                    self.send_response(403);self.end_headers();return
                self.send_response(200);self.send_header("Content-Length",str(len(payload)));self.end_headers();self.wfile.write(payload)
        srv=ThreadingHTTPServer(("127.0.0.1",0),Handler);thread=threading.Thread(target=srv.serve_forever,daemon=True);thread.start()
        try:
            origin="http"+"://127.0.0.1:"+str(srv.server_port)
            client=core.HttpSource(origin,core.PATHS,"Bearer synthetic-test")
            self.assertEqual(client.get(path),self.src.data[path])
            with self.assertRaises(ValueError):client.get("/not-allowed")
        finally:srv.shutdown();srv.server_close();thread.join(5)
