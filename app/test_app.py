"""Smoke tests for the Cats vs Dogs app: start the real server and call its endpoints.

Run: python -m unittest -v test_app.py   (standard library only)
"""
import json
import os
import socket
import subprocess
import sys
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class CatsVsDogsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.port = free_port()
        env = {**os.environ, "PORT": str(cls.port), "APP_VERSION": "test", "REDIS_HOST": ""}
        cls.proc = subprocess.Popen([sys.executable, str(Path(__file__).parent / "app.py")], env=env,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(50):  # wait up to 5 s for the server to listen
            try:
                cls.get("/healthz")
                return
            except OSError:
                time.sleep(0.1)
        raise RuntimeError("server did not start")

    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate()
        cls.proc.wait(5)

    @classmethod
    def get(cls, path):
        with urllib.request.urlopen(f"http://127.0.0.1:{cls.port}{path}", timeout=5) as r:
            body = r.read()
            return r.status, (json.loads(body) if "json" in r.headers["Content-Type"] else body)

    def test_ui_served(self):
        status, body = self.get("/")
        self.assertEqual(status, 200)
        self.assertIn(b"<html", body.lower())

    def test_health_and_ready(self):
        self.assertEqual(self.get("/healthz")[1]["status"], "alive")
        self.assertEqual(self.get("/readyz")[1]["status"], "ready")

    def test_info_reports_version(self):
        info = self.get("/api/info")[1]
        self.assertEqual(info["version"], "test")
        self.assertEqual({o["id"] for o in info["options"]}, {"cats", "dogs"})

    def test_vote_counts(self):
        self.get("/api/reset")
        self.get("/api/vote?option=cats")
        self.get("/api/vote?option=cats")
        _, res = self.get("/api/vote?option=dogs")
        self.assertEqual(res["results"]["cats"], 2)
        self.assertEqual(res["results"]["dogs"], 1)

    def test_unknown_option_rejected(self):
        with self.assertRaises(urllib.error.HTTPError) as e:
            self.get("/api/vote?option=hamsters")
        self.assertEqual(e.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
