#!/usr/bin/env python3
"""Tests of blood_telemetry.py and report.py against a stand-in compiler (no Blood needed, about 1 s)."""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))

FAKE = r"""#!/bin/sh
for a in "$@"; do
  case $a in
    --self-profile-trace=*)
      echo '{"traceEvents":[{"name":"emit","ph":"X","ts":1,"dur":500}],"metadata":{"wall_ns":9000,"slowest":[{"stage":"test_run","name":"p.a","ns":5}]}}' > "${a#*=}";;
    die) kill -TERM $$;;
  esac
done
echo out-line
echo err-line >&2
echo "ok listed=0 picked=3 executed=1 passed=3 failed=0 skipped=0 refused=0 cached=2"
exit 3
"""


class Telemetry(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.fake = os.path.join(self.tmp.name, "fake-blood")
        with open(self.fake, "w") as f:
            f.write(FAKE)
        os.chmod(self.fake, 0o755)
        self.dir = os.path.join(self.tmp.name, "data")
        self.env = dict(os.environ, BLOOD_BIN=self.fake, BLOOD_TELEMETRY_DIR=self.dir)
        for k in ("BLOOD_TELEMETRY", "BLOOD_TELEMETRY_PHASES", "BLOOD_DAEMON", "BLOOD_TELEMETRY_QUEUE_WAIT"):
            self.env.pop(k, None)

    def run_it(self, *args, script="blood_telemetry.py", **kw):
        kw.setdefault("capture_output", True)
        return subprocess.run([sys.executable, os.path.join(HERE, script), *args], env=self.env, cwd=self.tmp.name, **kw)

    def lines(self, n=1):
        """The records, once there are n: they are written after the run has ended."""
        for _ in range(500):
            try:
                with open(os.path.join(self.dir, "spans.jsonl")) as f:
                    got = f.read().splitlines()
                if len(got) >= n:
                    return got
            except OSError:
                pass
            time.sleep(0.01)
        self.fail("no record")

    def test_output_status_and_spans(self):
        secret = os.path.expanduser("~/x")
        got = self.run_it("test", secret, "a@b.example", "--", "token")
        plain = subprocess.run([self.fake, "test"], capture_output=True)
        self.assertEqual((got.stdout, got.stderr, got.returncode), (plain.stdout, plain.stderr, 3))
        line = self.lines()[0]
        self.assertNotIn(os.path.expanduser("~"), line)
        self.assertNotIn("a@b.example", line)
        self.assertNotIn("token", line)
        spans = json.loads(line)["resourceSpans"][0]["scopeSpans"][0]["spans"]
        self.assertEqual([s["name"] for s in spans], ["blood test", "emit"])
        self.assertEqual(spans[1]["parentSpanId"], spans[0]["spanId"])
        root = {a["key"]: a["value"] for a in spans[0]["attributes"]}
        self.assertEqual(root["blood.tests.cached"], {"intValue": "2"})
        self.assertEqual(root["process.exit.code"], {"intValue": "3"})
        self.assertEqual(os.listdir(os.path.join(self.dir, "tmp")), [])

    def test_one_stream_keeps_its_order(self):
        got = self.run_it("test", capture_output=False, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(got.stdout.splitlines()[:2], [b"out-line", b"err-line"])

    def test_signal_and_off_switch(self):
        self.assertEqual(self.run_it("build", "die").returncode, -15)
        self.lines()
        self.env["BLOOD_TELEMETRY"] = "0"
        self.assertEqual(self.run_it("check").returncode, 3)
        self.assertEqual(len(self.lines()), 1)

    def test_cap(self):
        self.env["BLOOD_TELEMETRY_MAX_MB"] = "0.004"
        for _ in range(12):
            self.run_it("check")
            time.sleep(0.1)
        size = sum(os.path.getsize(os.path.join(self.dir, n)) for n in os.listdir(self.dir) if n.endswith(".jsonl"))
        self.assertLess(size, 8000)

    def test_report(self):
        self.run_it("test")
        self.run_it("check")
        self.lines(2)
        out = self.run_it("--dir", self.dir, script="report.py").stdout.decode()
        for part in ("2 runs", "Slowest runs", "emit", "tests cached", "p.a"):
            self.assertIn(part, out)
        out = self.run_it("--dir", self.dir, "--compare", "..1h", "1h..", script="report.py").stdout.decode()
        self.assertIn("A: 0 runs    B: 2 runs", out)


if __name__ == "__main__":
    unittest.main()
