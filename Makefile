.PHONY: up
up:
	DOCKER_BUILDKIT=1 docker compose up -d --build --remove-orphans

.PHONY: down
down:
	docker compose down

.PHONY: logs
logs:
	docker compose logs -f

.PHONY: shell
shell:
	docker compose exec app /bin/bash