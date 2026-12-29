import json
import os
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

import yaml

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from provider.renderzy import RenderzyProvider, ToolProviderCredentialValidationError  # noqa: E402
from tools.check_balance import CheckBalanceTool  # noqa: E402
from tools.generate_image import GenerateImageTool  # noqa: E402
from tools.generate_video import GenerateVideoTool  # noqa: E402


class MockDifyHandler(BaseHTTPRequestHandler):
    polls = {}

    def log_message(self, *args):
        pass

    def _json(self, code, payload):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode("utf-8"))

    def do_GET(self):
        if self.headers.get("Authorization") != "Bearer rzy_dify_test":
            self._json(401, {"error": "Unauthorized"})
            return
        if self.path == "/api/v1/me":
            self._json(200, {"credits": 37, "paidCredits": 35, "bonusCredits": 2})
            return
        if self.path.startswith("/api/v1/jobs/"):
            jid = self.path[len("/api/v1/jobs/") :]
            cnt = self.polls.get(jid, 0) + 1
            self.polls[jid] = cnt
            if cnt == 1:
                self._json(200, {"ok": True, "job": {"id": jid, "status": "running", "refunded": False}})
            elif jid == "job_dify_fail":
                self._json(200, {"ok": True, "job": {"id": jid, "status": "failed", "refunded": True, "errorMessage": "Upstream err"}})
            else:
                self._json(200, {"ok": True, "job": {"id": jid, "status": "succeeded", "refunded": False, "downloadUrl": f"https://renderzy.com/api/v1/media/{jid}"}})
            return
        self.send_response(404)
        self.end_headers()

    def do_POST(self):
        if self.headers.get("Authorization") != "Bearer rzy_dify_test":
            self._json(401, {"error": "Unauthorized"})
            return
        ln = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(ln).decode("utf-8"))
        if self.path == "/api/v1/generate":
            if body["modelSlug"] == "seedream-5-5":
                self._json(200, {"ok": True, "job": {"id": "job_dify_img", "status": "succeeded", "downloadUrl": "https://renderzy.com/api/v1/media/job_dify_img"}})
                return
            jid = "job_dify_fail" if "FAIL" in body["prompt"] else "job_dify_vid"
            self.polls[jid] = 0
            self._json(202, {"ok": True, "job": {"id": jid, "status": "queued"}})
            return
        self.send_response(404)
        self.end_headers()


class TestDifyPluginRenderzy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        MockDifyHandler.polls = {}
        cls.server = HTTPServer(("127.0.0.1", 0), MockDifyHandler)
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_all_yaml_manifests_valid(self):
        for rel in [
            "manifest.yaml",
            "provider/renderzy.yaml",
            "tools/generate_video.yaml",
            "tools/generate_image.yaml",
            "tools/check_balance.yaml",
        ]:
            doc = yaml.safe_load(open(os.path.join(REPO_ROOT, rel), "r", encoding="utf-8").read())
            self.assertIsInstance(doc, dict)

    def test_provider_credential_validation(self):
        prov = RenderzyProvider()
        prov._validate_credentials({"api_key": "rzy_dify_test", "base_url": self.base_url})
        with self.assertRaises(ToolProviderCredentialValidationError):
            prov._validate_credentials({"api_key": "bad_key", "base_url": self.base_url})

    def test_tools_balance_image_video_and_refund(self):
        creds = {"api_key": "rzy_dify_test", "base_url": self.base_url}

        bal_msgs = list(CheckBalanceTool(creds)._invoke({}))
        self.assertEqual(bal_msgs[0]["message"]["paid_credits"], 35)

        img_msgs = list(GenerateImageTool(creds)._invoke({"model_slug": "seedream-5-5", "prompt": "Studio mug"}))
        self.assertEqual(img_msgs[0]["message"]["job_id"], "job_dify_img")

        vid_msgs = list(
            GenerateVideoTool(creds)._invoke(
                {"model_slug": "minimax-h3", "prompt": "Orbit shot", "poll_interval_sec": 0.01, "max_polls": 5}
            )
        )
        self.assertTrue(vid_msgs[0]["message"]["ok"])
        self.assertIn("download=1", vid_msgs[0]["message"]["download_url"])

        fail_msgs = list(
            GenerateVideoTool(creds)._invoke(
                {"model_slug": "minimax-h3", "prompt": "FAIL test", "poll_interval_sec": 0.01, "max_polls": 5}
            )
        )
        self.assertFalse(fail_msgs[0]["message"]["ok"])
        self.assertTrue(fail_msgs[0]["message"]["refunded"])


if __name__ == "__main__":
    unittest.main()
