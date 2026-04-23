NAME = stockholm
IMAGE = $(NAME)-image
CONTAINER = $(NAME)-container

CONTAINER_VENV_DIR ?= /home/.venv

all: build run

build:
	docker build -t $(IMAGE) .

run:
	docker rm -f $(CONTAINER) >/dev/null 2>&1 || true
	docker run -d \
		--name $(CONTAINER) \
		$(IMAGE)
	docker exec $(CONTAINER) /bin/bash -lc 'if [ ! -d "$(CONTAINER_VENV_DIR)" ]; then python3 -m venv "$(CONTAINER_VENV_DIR)"; "$(CONTAINER_VENV_DIR)/bin/pip" install --upgrade pip; fi'

venv:
	@echo "Creando virtualenv en el contenedor: $(CONTAINER_VENV_DIR)..."
	docker exec $(CONTAINER) /bin/bash -lc 'python3 -m venv "$(CONTAINER_VENV_DIR)" && "$(CONTAINER_VENV_DIR)/bin/pip" install --upgrade pip'

deps: venv
	@echo "Instalando dependencias en el contenedor..."
	docker exec $(CONTAINER) /bin/bash -lc 'if [ -f /home/requirements.txt ]; then "$(CONTAINER_VENV_DIR)/bin/pip" install -r /home/requirements.txt; fi'

install: deps
	@echo "Instalación completada dentro del contenedor."

stop:
		docker stop $(CONTAINER)

start:
		docker start $(CONTAINER)

restart: stop start

rm:
		docker rm -f $(CONTAINER)

rmi:
		docker rmi -f $(IMAGE)

clean: rm rmi

logs:
		docker logs -f $(CONTAINER)

exec:
		docker start $(CONTAINER) >/dev/null 2>&1 || docker run -d --name $(CONTAINER) $(IMAGE) >/dev/null
		docker exec -it $(CONTAINER) /bin/bash

shell: exec

re: clean all exec
