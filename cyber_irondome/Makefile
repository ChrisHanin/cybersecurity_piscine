# =============================================================================
# Makefile — IronDome
# Uso:
#   make install     → instala dependencias en el sistema (requiere root)
#   make venv        → crea entorno virtual Python (no requiere root)
#   make setup       → crea /var/log/irondome con permisos correctos
#   make run         → lanza el daemon con paths por defecto
#   make test        → ejecuta todos los tests
#   make stop        → para el daemon
#   make clean       → elimina logs y backup de test
# =============================================================================

PYTHON      = python3
VENV_DIR    = .venv
VENV_PYTHON = $(VENV_DIR)/bin/python3
LOG_DIR     = /var/log/irondome
LOG_FILE    = $(LOG_DIR)/irondome.log

.PHONY: all install venv setup run test stop clean

all: setup

# Instala psutil a nivel sistema (requiere sudo)
install:
	sudo apt-get update -qq
	sudo apt-get install -y python3-psutil openssl
	@echo "✅ System dependencies installed"

# Crea un entorno virtual con psutil (no requiere sudo)
venv:
	$(PYTHON) -m venv $(VENV_DIR)
	$(VENV_PYTHON) -m pip install --upgrade pip
	$(VENV_PYTHON) -m pip install psutil
	@echo "✅ Virtual environment ready at $(VENV_DIR)"
	@echo "   To use it: source $(VENV_DIR)/bin/activate"

# Crea el directorio de logs con permisos root
setup:
	sudo mkdir -p $(LOG_DIR)
	sudo chmod 755 $(LOG_DIR)
	sudo touch $(LOG_FILE)
	sudo chmod 644 $(LOG_FILE)
	@echo "✅ Log directory ready at $(LOG_DIR)"

# Lanza el daemon con paths por defecto
run: setup
	sudo $(PYTHON) irondome.py
	@echo "✅ IronDome daemon started"

# Lanza el daemon con paths personalizados:  make run-path PATH="/tmp /home"
run-path: setup
	sudo $(PYTHON) irondome.py $(PATH_ARG)

# Para el daemon
stop:
	sudo pkill -f irondome.py || true
	@echo "✅ IronDome stopped"

# Ejecuta todos los tests (algunos tardan >60s por el backup test)
test: setup
	@echo "Running: test_root"
	sudo $(PYTHON) test_root.py
	@echo ""
	@echo "Running: test_daemon"
	sudo $(PYTHON) test_daemon.py
	@echo ""
	@echo "Running: test_memory"
	sudo $(PYTHON) test_memory.py
	@echo ""
	@echo "Running: test_entropy"
	sudo $(PYTHON) test_entropy.py
	@echo ""
	@echo "Running: test_file_change"
	sudo $(PYTHON) test_file_change.py
	@echo ""
	@echo "Running: test_crypto"
	sudo $(PYTHON) test_crypto.py
	@echo ""
	@echo "Running: test_backup (tarda ~65s)"
	sudo $(PYTHON) test_backup.py
	@echo ""
	@echo "✅ All tests done"

# Limpia ficheros temporales
clean:
	sudo pkill -f irondome.py || true
	sudo rm -rf /tmp/irondome_test_* $(LOG_DIR) ~/irondome_backup
	rm -rf $(VENV_DIR)
	@echo "✅ Cleaned"
