"""Run the simulator and check that client writes are logged with their source."""
import os
import socket
import struct
import subprocess
import sys
import tempfile
import time
import unittest

SIM = os.path.join(os.path.dirname(__file__), "..", "files", "process_sim.py")
sys.path.insert(0, os.path.dirname(SIM))
import process_sim  # noqa: E402


def request(port, pdu):
    with socket.create_connection(("127.0.0.1", port), 5) as sock:
        sock.sendall(struct.pack(">HHHB", 1, 0, len(pdu) + 1, 1) + pdu)
        return sock.recv(256)[7:]


class ProcessSimTest(unittest.TestCase):
    def test_level_follows_setpoint(self):
        for setpoint in (15, 85):
            level = 50
            for _ in range(60):
                level, _pump = process_sim.step(level, setpoint, 1)
            self.assertLessEqual(abs(level - setpoint), 1)

    def test_writes_are_logged(self):
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "writes.log")
            proc = subprocess.Popen(
                [sys.executable, SIM, "--bind", "127.0.0.1", "--port", str(port), "--log", path],
                stdout=subprocess.DEVNULL,
            )
            try:
                for _ in range(50):
                    try:
                        request(port, struct.pack(">BHH", 3, 0, 4))
                        break
                    except OSError:
                        time.sleep(0.1)
                self.assertEqual(request(port, struct.pack(">BHH", 6, 2, 85))[0], 6)
                self.assertEqual(request(port, struct.pack(">BHHBHH", 16, 2, 2, 4, 15, 0))[0], 16)
                reply = request(port, struct.pack(">BHH", 3, 2, 2))
                self.assertEqual(struct.unpack(">HH", reply[2:6]), (15, 0))
            finally:
                proc.terminate()
                proc.wait(5)
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        self.assertIn("src=127.0.0.1 fc=6 register=2 name=setpoint old=50 new=85", text)
        self.assertIn("src=127.0.0.1 fc=16 register=2 name=setpoint old=85 new=15", text)
        self.assertIn("register=3 name=inlet_valve old=1 new=0", text)
        self.assertEqual(text.count("modbus write"), 3)


if __name__ == "__main__":
    unittest.main()
