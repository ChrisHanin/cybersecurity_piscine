#!/usr/bin/env python3
"""
Test: Detección de abuso de lectura de disco.
Genera >50 MB de I/O real en el intervalo de monitoreo (5s).
"""
import os
import subprocess
import time
import shutil

TEST_DIR = "/tmp/irondome_test_disk"
LOG_FILE = "/var/log/irondome/irondome.log"

os.makedirs(TEST_DIR, exist_ok=True)

# Crear fichero de 60 MB para superar el umbral de 50 MB en una sola lectura
print("Creating 60 MB test file...")
with open(f"{TEST_DIR}/bigfile.bin", "wb") as f:
    for _ in range(60):
        f.write(os.urandom(1024 * 1024))

proc = subprocess.Popen(["sudo", "python3", "irondome.py", TEST_DIR])
time.sleep(2)

print("Reading file to trigger disk I/O...")

# Limpiar la page cache del kernel para forzar lectura real del disco
os.system("echo 3 > /proc/sys/vm/drop_caches 2>/dev/null || true")

# Leer con dd para evitar que Python reutilice el buffer de memoria
os.system(f"dd if={TEST_DIR}/bigfile.bin of=/dev/null bs=1M 2>/dev/null")

# Segunda pasada para asegurarse de superar los 50 MB en el intervalo
os.system("echo 3 > /proc/sys/vm/drop_caches 2>/dev/null || true")
os.system(f"dd if={TEST_DIR}/bigfile.bin of=/dev/null bs=1M 2>/dev/null")

time.sleep(6)  # Esperar que el daemon detecte el pico de I/O

proc.terminate()
proc.wait()

with open(LOG_FILE) as f:
    logs = f.read()

assert "High disk read activity detected" in logs, \
    f"Disk read alert not found in logs.\nLog tail:\n{logs[-800:]}"
print("✅ Disk read detection works")

shutil.rmtree(TEST_DIR, ignore_errors=True)
