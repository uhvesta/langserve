#!/usr/bin/env python3
"""Tests of blood_telemetry.py and report.py against a stand-in compiler (no Blood needed, about 1 s)."""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
import xml.dom.minidom

import memprof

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


class Memory(unittest.TestCase):
    setUp, run_it, lines = Telemetry.setUp, Telemetry.run_it, Telemetry.lines
    FIXTURE = os.path.join(HERE, "testdata-malloc_history.txt")

    def test_names_and_recursion(self):
        self.assertEqual(memprof.clean("0x1 (blood-dbg.bin) blood$blood_blood.drive.main$" + "9e" * 16), "drive.main")
        self.assertEqual(memprof.clean("0x1 (b) blood$blood_blood.drive.qv2_run_in_742399db60481134f8d$" + "1a" * 16),
                         "drive.qv2_run_in")
        self.assertEqual(memprof.fold(["m", "a", "b", "a", "b", "c"]), ("m", "a", "b", "c"))
        self.assertEqual(memprof.owner(("main", "own.solve", "std.vec.push", "_realloc")), "own.solve")

    def test_render(self):
        out = os.path.join(self.tmp.name, "out")
        got = memprof.render(self.FIXTURE, out)
        with open(self.FIXTURE) as f:
            bytes_in = sum(int(m[1]) for m in re.finditer(r"^\d+ calls? for (\d+) bytes", f.read(), re.M))
        self.assertEqual(got["live_bytes"], bytes_in)
        with open(os.path.join(out, "stacks.folded")) as f:
            self.assertEqual(sum(int(line.rsplit(" ", 1)[1]) for line in f), bytes_in)
        for name in ("flamegraph.svg", "icicle.svg"):
            xml.dom.minidom.parse(os.path.join(out, name))
        with open(os.path.join(out, "profile.html")) as f:
            page = f.read()
        self.assertNotIn("http://", page)
        self.assertNotIn("__TREE__", page)

    def test_vmmap(self):
        got = memprof.parse_vmmap(
            "Physical footprint:         2.0G\n\nMALLOC ZONE   SIZE\n=====\n"
            "DefaultMallocZone_0x10 36.2M 352K 352K 816K 249 31M 1M 3% 18\nTOTAL 40M 1M 1M 0K 250 32M 1M 4% 20\n")
        self.assertEqual(got["footprint_bytes"], 2 << 30)
        self.assertEqual(got["malloc_total"]["frag_percent"], 4.0)
        self.assertEqual(got["malloc_zones"][0]["zone"], "DefaultMallocZone")

    @unittest.skipUnless(sys.platform == "darwin", "footprints are read on macOS")
    def test_peak_and_timeline(self):
        with open(self.fake, "w") as f:
            f.write("#!%s\nimport time\nx = bytearray(b'x') * (80 << 20)\ntime.sleep(0.5)\n" % sys.executable)
        self.assertEqual(self.run_it("check").returncode, 0)
        root = json.loads(self.lines()[0])["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
        a = {x["key"]: x["value"] for x in root["attributes"]}
        self.assertGreater(int(a["blood.mem.peak_footprint_bytes"]["intValue"]), 80 << 20)
        path = os.path.join(self.dir, "metrics.jsonl")
        for _ in range(300):
            if os.path.exists(path) and os.path.getsize(path):
                break
            time.sleep(0.01)
        with open(path) as f:
            doc = json.loads(f.readline())["resourceMetrics"][0]
        self.assertIn({"key": "blood.trace_id", "value": {"stringValue": root["traceId"]}}, doc["resource"]["attributes"])
        points = doc["scopeMetrics"][0]["metrics"][0]["gauge"]["dataPoints"]
        self.assertGreater(max(int(p["asInt"]) for p in points), 80 << 20)
        out = self.run_it("--dir", self.dir, script="report.py").stdout.decode()
        self.assertIn("Peak memory by verb", out)


if __name__ == "__main__":
    unittest.main()
