up:
	docker-compose up --build

down:
	docker-compose down

restart:
	docker-compose down && docker-compose up --build

logs:
	docker-compose logs -f

clean:
	 docker-compose down -v --remove-orphans
	  docker network prune -f 

re: clean up