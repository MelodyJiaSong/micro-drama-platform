PYTHON ?= python

dev:
	$(PYTHON) -m apps.cli.main status
test:
	$(PYTHON) -m pytest -q
lint:
	$(PYTHON) -m compileall -q apps libs
build: lint
