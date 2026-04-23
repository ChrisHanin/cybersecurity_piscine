NAME = inquisitor

all: run

build:
	docker-compose build

run:
	docker-compose up -d --build

down:
	docker-compose down -v

rm:
	docker-compose down -v --rmi all

clean: rm

logs:
	docker-compose logs -f

s1:
	docker exec -it inquisitor-container1 /bin/bash

s2:
	docker exec -it inquisitor-container2 /bin/bash

s3:
	docker exec -it inquisitor-container3 /bin/bash

re: clean all

