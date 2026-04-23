#!/usr/bin/env python3
"""
Test: Detección de cambios en ficheros monitorizados.
El daemon necesita dos ciclos: uno para memorizar el hash inicial,
otro para detectar el cambio. Por eso esperamos >10s.
"""
import os
import subprocess
import time
import shutil

TEST_DIR = "/tmp/irondome_test_file"
LOG_FILE = "/var/log/irondome/irondome.log"

os.makedirs(TEST_DIR, exist_ok=True)

with open(f"{TEST_DIR}/test.txt", "w") as f:
    f.write("initial")

proc = subprocess.Popen(["sudo", "python3", "irondome.py", TEST_DIR])
time.sleep(7)  # Esperar que el primer hash se registre (ciclo 1)

# Modificar el fichero
with open(f"{TEST_DIR}/test.txt", "a") as f:
    f.write(" change")

time.sleep(6)  # Esperar el segundo ciclo para detectar el cambio

proc.terminate()
proc.wait()

with open(LOG_FILE) as f:
    logs = f.read()

assert "File changed" in logs, \
    f"File change not detected.\nLog tail:\n{logs[-500:]}"
print("✅ File change detected")

shutil.rmtree(TEST_DIR, ignore_errors=True)
