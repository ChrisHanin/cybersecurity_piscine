# Makefile básico para ft_otp

PYTHON ?= python3
VENV_DIR ?= .venv
PIP ?= $(VENV_DIR)/bin/pip
PY ?= $(VENV_DIR)/bin/python

.PHONY: help install venv deps run clean

help:
	@echo "Uso: make [target]"
	@echo "Targets disponibles:"
	@echo "  install    - crea .venv y instala dependencias" 
	@echo "  venv       - crea virtualenv en $(VENV_DIR)" 
	@echo "  deps       - instala requirements (qrcode, cryptography...)" 
	@echo "  run        - ejecuta ft_otp.py con argumentos (ej: make run ARGS=\"-g keyfile.txt\")" 
	@echo "  clean      - elimina .venv y archivos temporales" 

venv:
	@echo "Creando virtualenv en $(VENV_DIR)..."
	$(PYTHON) -m venv $(VENV_DIR)
	$(PIP) install --upgrade pip

deps: venv
	@echo "Instalando dependencias..."
	$(PIP) install qrcode cryptography pyotp Pillow

install: deps
	@echo "Instalación completada. Usa 'make run ARGS=\"-g archivo\"'"

run:
	if [ ! -d "$(VENV_DIR)" ]; then \
		$(MAKE) install; \
	fi
	$(PY) ft_otp.py $(ARGS)

clean:
	rm -rf $(VENV_DIR)
	@echo "Limpiado: $(VENV_DIR) eliminado."