# IronDome

Daemon de monitorización anti-ransomware para Linux.

---

## Orden de comandos (cópialo tal cual en la VM)

```bash
# 1. Clonar / copiar los ficheros del proyecto en la VM
#    (sube los .py y el Makefile al mismo directorio)

# 2. Instalar la única dependencia del sistema (psutil + openssl)
sudo apt-get update && sudo apt-get install -y python3-psutil openssl

# 3. Crear el directorio de logs con los permisos correctos
sudo mkdir -p /var/log/irondome
sudo chmod 755 /var/log/irondome
sudo touch /var/log/irondome/irondome.log

# 4. Lanzar el daemon (paths por defecto: /etc /var /home)
sudo python3 irondome.py

# --- O con paths concretos ---
sudo python3 irondome.py /etc /home /tmp

# 5. Ver los logs en tiempo real (en otra terminal)
sudo tail -f /var/log/irondome/irondome.log

# 6. Comprobar que el daemon está corriendo
ps aux | grep irondome

# 7. Parar el daemon cuando quieras
sudo pkill -f irondome.py
```

---

## Ejecutar los tests

Cada test lanza su propia instancia del daemon, espera el resultado y la para.
Ejecuta uno a uno o usa el Makefile.

```bash
# Test individual
sudo python3 test_root.py
sudo python3 test_daemon.py
sudo python3 test_memory.py
sudo python3 test_entropy.py
sudo python3 test_file_change.py
sudo python3 test_crypto.py
sudo python3 test_disk_read.py
sudo python3 test_backup.py      # ⚠️  tarda ~65s (espera el ciclo de backup)

# O todos de golpe con make:
make test
```

---

## ¿Cuándo usar venv?

**En este proyecto NO es necesario.** `psutil` está disponible como paquete del sistema (`python3-psutil`), que es lo más limpio en una VM Linux.

Usa venv solo si:
- No tienes permisos para instalar paquetes del sistema, o
- Necesitas aislar la versión de psutil de otros proyectos.

```bash
# Crear venv (opcional)
python3 -m venv .venv
source .venv/bin/activate
pip install psutil

# Lanzar con venv activo
sudo .venv/bin/python3 irondome.py
```

---

## Estructura del proyecto

```
irondome.py          ← daemon principal
test_root.py         ← test: solo ejecutable como root
test_daemon.py       ← test: corre como daemon
test_memory.py       ← test: uso de memoria ≤ 100 MB
test_entropy.py      ← test: detección de alta entropía
test_file_change.py  ← test: detección de cambios en ficheros
test_crypto.py       ← test: detección de actividad criptográfica
test_disk_read.py    ← test: detección de abuso de lectura de disco
test_backup.py       ← test: backup incremental (bonus)
Makefile             ← automatización de tareas
requirements.txt     ← dependencia pip (psutil)
```

---

## Logs

Todos los eventos se guardan en `/var/log/irondome/irondome.log`:

```
2025-04-01 12:00:01 - WARNING - High disk read activity detected: 52.3 MB
2025-04-01 12:00:01 - WARNING - High entropy detected: /tmp/random.bin (7.99)
2025-04-01 12:00:06 - WARNING - File changed: /etc/hosts
2025-04-01 12:00:06 - WARNING - Cryptographic activity detected: PID 1234 - openssl
2025-04-01 12:00:06 - INFO    - Backup created: /root/irondome_backup/tmp/file.txt
```
