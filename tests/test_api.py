import json, threading, unittest
from urllib.request import urlopen
from urllib.error import HTTPError
from wsgiref.simple_server import make_server
from service import plan,application

class Unit(unittest.TestCase):
    def test_exact(self): self.assertEqual(plan(12,6),dict(cartons=2,full=2,remainder=0))
    def test_zero(self): self.assertEqual(plan(0,6)['cartons'],0)
    def test_limit(self): self.assertEqual(plan(2**63-1,2)['cartons'],2**62)
    def test_invalid(self):
        for args in [(-1,1),(1,0),(2**63,1)]:
            with self.assertRaises(ValueError): plan(*args)

class LiveHTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=make_server("127.0.0.1",0,application)
        cls.worker=threading.Thread(target=cls.server.serve_forever)
        cls.worker.start()
        cls.base=f"http://127.0.0.1:{cls.server.server_port}"
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.worker.join(); cls.server.server_close()
    def test_pack_order(self):
        with urlopen(self.base+"/plan?items=17&capacity=6",timeout=3) as r:
            self.assertEqual(json.load(r),dict(cartons=3,full=2,remainder=5))
    def test_bad_order(self):
        with self.assertRaises(HTTPError) as err: urlopen(self.base+"/plan?items=4&capacity=0",timeout=3)
        self.assertEqual(err.exception.code,400)
