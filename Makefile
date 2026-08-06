VENV = .venv
PYTHON = $(VENV)/bin/python3
PIP = $(VENV)/bin/pip
DIST = dist

$(VENV):
		python3 -m venv $(VENV)
		$(PYTHON) -m pip install --upgrade pip
		$(PIP) install rich
		$(PIP) install mlx-2.2-py3-none-any.whl
		$(PIP) install mypy
		$(PIP) install flake8
		$(PIP) install mazegen-1.0.0-py3-none-any.whl
install: $(VENV)

run: install
	@$(PYTHON) a_maze_ing.py config.txt

clean:
	@rm -rf $(VENV) __pycache__ .mypy_cache maze.txt dist *.egg-info dist mazegen/__pycache__ renderer/__pycache__

rmcache:
	@rm -rf __pycache__ mazegen/__pycache__ renderer/__pycache__ maze.txt

$(DIST):
		@$(PIP) install build;
		@$(PYTHON) -m build;

build: install $(DIST)

lint: install
	@$(PYTHON) -m flake8 . --exclude=$(VENV),__pycache__
	@$(PYTHON) -m mypy . --warn-return-any --warn-unused-ignores \
				--ignore-missing-imports \
				--disallow-untyped-defs \
				--check-untyped-defs

lint-strict: install
	@$(PYTHON) -m flake8 . --exclude=$(VENV),__pycache__
	@$(PYTHON) -m mypy . --ignore-missing-imports --strict