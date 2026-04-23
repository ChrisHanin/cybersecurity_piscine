#!/usr/bin/env python3
"""
Test: Detección de alta entropía (ficheros cifrados/aleatorios).
"""
import os
import subprocess
import time
import shutil

TEST_DIR = "/tmp/irondome_test_entropy"
LOG_FILE = "/var/log/irondome/irondome.log"

os.makedirs(TEST_DIR, exist_ok=True)

# 10 KB de datos completamente aleatorios → entropía ~8 bits
with open(f"{TEST_DIR}/random.bin", "wb") as f:
    f.write(os.urandom(1024 * 10))

proc = subprocess.Popen(["sudo", "python3", "irondome.py", TEST_DIR])
time.sleep(6)

proc.terminate()
proc.wait()

with open(LOG_FILE) as f:
    logs = f.read()

assert "High entropy detected" in logs, \
    f"High entropy not detected in log.\nLog tail:\n{logs[-500:]}"
print("✅ High entropy detection works")

shutil.rmtree(TEST_DIR, ignore_errors=True)
