#!/usr/bin/env python3
# =============================================================================
# IRONDOME — Ransomware/Crypto-Attack Detection Daemon
# =============================================================================
# REQUISITOS PREVIOS:
#   sudo apt install python3-psutil  (o usa el venv, ver README)
#   sudo pip3 install psutil --break-system-packages
#
# USO:
#   # Ejecutar con paths específicos:
#   sudo python3 irondome.py /etc /var /home
#
#   # Ejecutar con paths por defecto (/etc, /var, /home):
#   sudo python3 irondome.py
#
#   # Ver logs en tiempo real:
#   sudo tail -f /var/log/irondome/irondome.log
#
#   # Comprobar que el daemon está corriendo:
#   ps aux | grep irondome
#
#   # Parar el daemon:
#   sudo pkill -f irondome.py
# =============================================================================

import os
import sys
import time
import logging
import hashlib
import threading
import psutil
import math
from pathlib import Path
from collections import Counter

# -------------------------- Configuration --------------------------
LOG_DIR = "/var/log/irondome"
LOG_FILE = os.path.join(LOG_DIR, "irondome.log")
DEFAULT_PATHS = ["/etc", "/var", "/home"]
CHECK_INTERVAL = 5
BACKUP_DIR = os.path.expanduser("~/irondome_backup")
BACKUP_INTERVAL = 60
MAX_MEMORY_MB = 100
ENTROPY_THRESHOLD = 7.5
DISK_READ_THRESHOLD_MB = 50
CRYPT_PROCESSES = ["openssl", "gpg", "ssh"]

# -------------------------- Setup Logging --------------------------
# Crear el directorio de logs antes de configurar el logger
try:
    os.makedirs(LOG_DIR, exist_ok=True)
except PermissionError:
    print("Cannot create log directory — run as root.")
    sys.exit(1)

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# -------------------------- Root Check --------------------------
if os.geteuid() != 0:
    print("This program must be run as root.")
    sys.exit(1)

# -------------------------- Utility Functions --------------------------
def calculate_entropy(file_path):
    """Calcula la entropía de Shannon de un fichero (0-8 bits).
    Valores altos (>7.5) sugieren datos cifrados o comprimidos."""
    try:
        counter = Counter()
        total = 0

        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                counter.update(chunk)
                total += len(chunk)

        if total == 0:
            return 0

        entropy = -sum(
            (count / total) * math.log2(count / total)
            for count in counter.values()
        )
        return entropy

    except Exception as e:
        logging.error(f"Entropy error on {file_path}: {e}")
        return 0


def calculate_hash(file_path):
    """Calcula SHA-256 de un fichero para detectar modificaciones."""
    try:
        sha256 = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                sha256.update(chunk)
        return sha256.hexdigest()
    except Exception as e:
        logging.error(f"Hash error on {file_path}: {e}")
        return None


# -------------------------- Global State --------------------------
file_hashes = {}

# Inicializar contador de disco de forma segura
try:
    last_disk_read = psutil.disk_io_counters().read_bytes
except Exception:
    last_disk_read = 0


# -------------------------- Memory Control --------------------------
def check_memory():
    """Comprueba si irondome supera el límite de 100 MB.
    Si lo supera, devuelve False para que el loop principal pause."""
    try:
        process = psutil.Process(os.getpid())
        mem_mb = process.memory_info().rss / 1024 / 1024

        if mem_mb > MAX_MEMORY_MB:
            logging.warning(f"Memory limit exceeded: {mem_mb:.2f} MB — slowing down")
            return False
    except Exception as e:
        logging.error(f"Memory check error: {e}")

    return True


# -------------------------- Monitoring --------------------------
def scan_paths(paths):
    """Escanea los paths monitorizados y devuelve una lista de alertas."""
    global last_disk_read
    alerts = []

    # ---- 1. Disk read abuse (se mide globalmente, no por path)
    try:
        current_read = psutil.disk_io_counters().read_bytes
        delta_mb = (current_read - last_disk_read) / 1024 / 1024

        if delta_mb > DISK_READ_THRESHOLD_MB:
            msg = f"High disk read activity detected: {delta_mb:.2f} MB"
            alerts.append(msg)

        last_disk_read = current_read
    except Exception as e:
        logging.error(f"Disk read error: {e}")

    # ---- 2. File hash + entropy scan
    for path in paths:
        p = Path(path)

        if not p.exists():
            logging.warning(f"Path does not exist: {path}")
            continue

        for file in p.rglob('*'):
            if not file.is_file():
                continue

            try:
                # Hash check: detecta cambios respecto al ciclo anterior
                current_hash = calculate_hash(file)
                if current_hash is None:
                    continue

                previous_hash = file_hashes.get(str(file))

                if previous_hash and previous_hash != current_hash:
                    alerts.append(f"File changed: {file}")

                file_hashes[str(file)] = current_hash

                # Entropy check: ficheros muy aleatorios → posible cifrado
                entropy = calculate_entropy(file)
                if entropy > ENTROPY_THRESHOLD:
                    alerts.append(f"High entropy detected: {file} ({entropy:.2f})")

            except Exception as e:
                logging.error(f"Error processing {file}: {e}")

    # ---- 3. Cryptographic process detection
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            name = proc.info['name'].lower() if proc.info['name'] else ""
            cmd = ' '.join(proc.info['cmdline']).lower() if proc.info['cmdline'] else ""

            if any(x in name or x in cmd for x in CRYPT_PROCESSES):
                alerts.append(
                    f"Cryptographic activity detected: "
                    f"PID {proc.info['pid']} - {proc.info['name']}"
                )

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return alerts


# -------------------------- Backup (Bonus) --------------------------
def perform_backup(paths):
    """Copia incremental de los paths monitorizados a ~/irondome_backup.
    Solo copia si el fichero no existe en destino o fue modificado."""
    try:
        os.makedirs(BACKUP_DIR, exist_ok=True)
    except Exception as e:
        logging.error(f"Cannot create backup dir: {e}")
        return

    for path in paths:
        p = Path(path)

        if not p.exists():
            continue

        for file in p.rglob('*'):
            if not file.is_file():
                continue

            try:
                dest = Path(BACKUP_DIR) / file.relative_to('/')
                os.makedirs(dest.parent, exist_ok=True)

                # Solo copiar si no existe o ha sido modificado
                if not dest.exists() or file.stat().st_mtime > dest.stat().st_mtime:
                    with open(file, 'rb') as src, open(dest, 'wb') as dst:
                        for chunk in iter(lambda: src.read(4096), b''):
                            dst.write(chunk)

                    logging.info(f"Backup created: {dest}")

            except Exception as e:
                logging.error(f"Backup error for {file}: {e}")


# -------------------------- Daemon --------------------------
def daemonize():
    """Convierte el proceso en un daemon POSIX (doble fork).
    Desconecta stdin/stdout/stderr y crea una nueva sesión."""

    # Primer fork: el proceso padre sale
    try:
        if os.fork() > 0:
            sys.exit(0)
    except OSError as e:
        logging.error(f"Fork #1 failed: {e}")
        sys.exit(1)

    # Nueva sesión para desvincularse del terminal
    os.setsid()

    # Segundo fork: evita que el daemon adquiera un terminal de control
    try:
        if os.fork() > 0:
            sys.exit(0)
    except OSError as e:
        logging.error(f"Fork #2 failed: {e}")
        sys.exit(1)

    # Redirigir stdin/stdout/stderr a /dev/null
    sys.stdout.flush()
    sys.stderr.flush()

    with open('/dev/null', 'rb') as f:
        os.dup2(f.fileno(), sys.stdin.fileno())

    with open('/dev/null', 'ab') as f:
        os.dup2(f.fileno(), sys.stdout.fileno())
        os.dup2(f.fileno(), sys.stderr.fileno())


# -------------------------- Main --------------------------
def main():
    """Loop principal: lanza el hilo de backup y ejecuta el scan periódico."""
    paths = sys.argv[1:] if len(sys.argv) > 1 else DEFAULT_PATHS

    logging.info(f"IronDome started. Monitoring: {paths}")

    # Hilo de backup en paralelo (daemon=True → muere con el proceso principal)
    def backup_loop():
        while True:
            try:
                perform_backup(paths)
            except Exception as e:
                logging.error(f"Backup loop error: {e}")
            time.sleep(BACKUP_INTERVAL)

    threading.Thread(target=backup_loop, daemon=True).start()

    # Loop de monitoreo principal
    while True:
        try:
            # Si consumimos demasiada RAM, pausar en lugar de crashear
            if not check_memory():
                time.sleep(CHECK_INTERVAL * 2)
                continue

            alerts = scan_paths(paths)

            for alert in alerts:
                logging.warning(alert)

        except Exception as e:
            logging.error(f"Main loop error: {e}")

        time.sleep(CHECK_INTERVAL)


# -------------------------- Entry --------------------------
if __name__ == "__main__":
    daemonize()
    main()
