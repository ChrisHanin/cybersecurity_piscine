#!/usr/bin/env python3
"""
Test: El programa corre como daemon en segundo plano.
Verifica que tras lanzar irondome.py el proceso persiste en el sistema.
"""
import subprocess
import time
import psutil

proc = subprocess.Popen(["sudo", "python3", "irondome.py"])
time.sleep(3)  # Esperar que el daemon haga su doble fork y se estabilice

# CORREGIDO: buscar por cmdline de forma robusta
found = False
for p in psutil.process_iter(['pid', 'cmdline']):
    try:
        cmdline = p.info.get('cmdline') or []
        if any('irondome.py' in arg for arg in cmdline):
            found = True
            break
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        continue

assert found, "❌ Daemon process not found after launch"
print("✅ Daemon running in background")

subprocess.run(["sudo", "pkill", "-f", "irondome.py"], capture_output=True)
proc.wait()
