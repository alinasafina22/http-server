.PHONY: install run test

install:
	poetry install --no-root

test:
	poetry run ab -n 10000 -c 100 http://127.0.0.1:9000/index.html

run:
	poetry run python main.py
