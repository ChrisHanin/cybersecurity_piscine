#!/usr/bin/env python3
"""
Test: Detección de actividad criptográfica (openssl, gpg, ssh).
"""
import subprocess
import time

LOG_FILE = "/var/log/irondome/irondome.log"

# Lanzar un proceso openssl de larga duración para que irondome lo vea
proc_test = subprocess.Popen(
    ["openssl", "rand", "-out", "/tmp/test_crypto.bin", "102400"]
)

irondome_proc = subprocess.Popen(["sudo", "python3", "irondome.py", "/tmp"])

time.sleep(6)  # Esperar un ciclo de monitoreo

proc_test.terminate()
irondome_proc.terminate()
irondome_proc.wait()

with open(LOG_FILE, "r") as log:
    logs = log.read()

assert "Cryptographic activity detected" in logs, \
    f"No cryptographic activity detected in log.\nLog tail:\n{logs[-500:]}"
print("✅ Cryptographic activity test passed")
