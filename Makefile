SRC = src main.py demo.py

.PHONY: format lint


format:
	isort $(SRC)
	black $(SRC)

lint:
	pylint $(SRC)
	pyright $(SRC)