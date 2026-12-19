import unittest,json,threading
from urllib.request import urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
from src.demo import BASE,readings,scenario,handler
class Tests(unittest.TestCase):
    def setUp(self): self.rows=readings(BASE/"data"/"sensors.csv")
    def test_scenario(self):
        self.assertGreater(scenario(self.rows,-.1)["illustrative_index"],scenario(self.rows)["illustrative_index"])
        with self.assertRaises(ValueError): scenario(self.rows,float("nan"))
    def test_http(self):
        with ThreadingHTTPServer(("127.0.0.1",0),handler(self.rows)) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            url=f"http://127.0.0.1:{server.server_port}"
            try:
                with urlopen(url+"/api/readings",timeout=3) as r: self.assertEqual(len(json.load(r)),12)
                with urlopen(url+"/api/scenario?ndvi_delta=-.1",timeout=3) as r: self.assertAlmostEqual(json.load(r)["ndvi"],.55)
                with urlopen(url+"/",timeout=3) as r: self.assertIn(b"Geo-Digital Twin",r.read())
                with urlopen(url+"/app.js",timeout=3) as r: self.assertIn(b"api/scenario",r.read())
                with self.assertRaises(HTTPError) as e: urlopen(url+"/api/scenario?ndvi_delta=nan",timeout=3)
                self.assertEqual(e.exception.code,400)
                with self.assertRaises(HTTPError) as e: urlopen(url+"/private",timeout=3)
                self.assertEqual(e.exception.code,404)
            finally: server.shutdown();thread.join()
