#!/usr/bin/env python3
"""
Test: Backup incremental en ~/irondome_backup.
El intervalo es 60s, así que esperamos 65s.
"""
import os
import subprocess
import time
import shutil

TEST_DIR = "/tmp/irondome_test_backup"
BACKUP_DIR = os.path.expanduser("~/irondome_backup")

os.makedirs(TEST_DIR, exist_ok=True)
with open(f"{TEST_DIR}/file.txt", "w") as f:
    f.write("backup test")

proc = subprocess.Popen(["sudo", "python3", "irondome.py", TEST_DIR])
time.sleep(65)  # Esperar un ciclo de backup completo (intervalo 60s)

proc.terminate()
proc.wait()

backup_file = os.path.join(BACKUP_DIR, "tmp/irondome_test_backup/file.txt")
assert os.path.exists(backup_file), \
    f"Backup file not found at {backup_file}"
print("✅ Backup created successfully")

shutil.rmtree(TEST_DIR, ignore_errors=True)
shutil.rmtree(BACKUP_DIR, ignore_errors=True)
