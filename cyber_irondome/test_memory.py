#!/usr/bin/env python3
"""
Test: Uso de memoria del daemon.
El daemon hace doble fork, por eso buscamos el proceso hijo por nombre,
no por PID del proceso que lanzamos con Popen.
"""
import os
import subprocess
import time
import psutil

proc = subprocess.Popen(["sudo", "python3", "irondome.py"])
time.sleep(3)  # Dar tiempo al doble fork para completarse

# CORREGIDO: después del doble fork el PID original ya no es el daemon.
# Buscamos el proceso irondome.py real entre todos los procesos.
daemon_proc = None
for p in psutil.process_iter(['pid', 'name', 'cmdline', 'memory_info']):
    try:
        cmdline = p.info.get('cmdline') or []
        if any('irondome.py' in arg for arg in cmdline):
            daemon_proc = p
            break
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        continue

assert daemon_proc is not None, "❌ Could not find irondome.py daemon process"

mem_mb = daemon_proc.memory_info().rss / 1024 / 1024
assert mem_mb <= 100, f"❌ Memory exceeded: {mem_mb:.2f} MB"
print(f"✅ Memory usage under 100 MB ({mem_mb:.2f} MB)")

# Limpiar
subprocess.run(["sudo", "pkill", "-f", "irondome.py"], capture_output=True)
proc.wait()
