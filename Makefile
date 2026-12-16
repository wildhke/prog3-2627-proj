SRC = src tests main.py demo.py

.PHONY: format lint test


format:
	isort $(SRC)
	black $(SRC)

lint:
	pylint $(SRC)
	pyright $(SRC)
	pyright tests

test:
	python -m coverage run -m unittest
	python -m coverage report
