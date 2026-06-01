.PHONY: install test fetch-all fetch-route

install:
	pip install -r requirements.txt

test:
	pytest

fetch-all:
	python -m casabus_casablanca.cli fetch-all

fetch-route:
	python -m casabus_casablanca.cli fetch-route --route-id 5
