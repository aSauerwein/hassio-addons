import os
import unittest
from unittest.mock import patch, Mock

os.environ["PRINTER_IP"] = "192.0.2.1"
from gateway import app, server

SUPERVISOR = {"REMOTE_ADDR": "172.30.32.2"}


class GatewayTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_requires_supervisor(self):
        self.assertEqual(self.client.get("/").status_code, 403)

    @unittest.skipIf(server, "standalone only")
    def test_standalone(self):
        with self.client.get("/", environ_base=SUPERVISOR) as page:
            self.assertIn(b"./logo.png", page.data)
            self.assertIn(b"Scan document feeder", page.data)
        self.assertEqual(self.client.get("/history", environ_base=SUPERVISOR).json["enabled"], False)

    @unittest.skipUnless(server, "existing server only")
    @patch("gateway.requests.request")
    def test_server(self, upstream):
        upstream.return_value = Mock(status_code=200, content=b"%PDF-sample",
                                     headers={"Content-Type": "application/pdf", "Cache-Control": "no-store"})
        r = self.client.post("/scan?source=Feeder", environ_base=SUPERVISOR,
                             headers={"X-Printer": "1", "Authorization": "Bearer example"})
        self.assertEqual(r.data, b"%PDF-sample")
        self.assertEqual(upstream.call_args.kwargs["params"], {"source": "Feeder"})
        self.assertNotIn("Authorization", upstream.call_args.kwargs["headers"])
        self.assertEqual(self.client.get("/history/" + "a"*32, environ_base=SUPERVISOR).status_code, 200)
        self.assertEqual(self.client.get("/anything", environ_base=SUPERVISOR).status_code, 404)
        self.assertEqual(self.client.post("/print", environ_base=SUPERVISOR).status_code, 403)
