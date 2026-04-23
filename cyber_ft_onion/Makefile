NAME = tor-nginx

IMAGE = $(NAME)-image
CONTAINER = $(NAME)-container

# docker exec -it tor-nginx-container cat /var/lib/tor/hidden_service/hostname
#  docker exec -it tor-nginx-container ssh user@localhost -p 4242

all: build run

build:
	docker build -t $(IMAGE) .

run:
	docker run -d \
		--name $(CONTAINER) \
		$(IMAGE)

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
	docker exec -it $(CONTAINER) /bin/bash

re: clean all