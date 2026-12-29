KAGGLE_DATASET = evgenyarbatov/marathon-running-times

DATA_DIR = data
SITE_DIR = site
PUBLIC_DIR = $(SITE_DIR)/public

.DEFAULT_GOAL := help

setup:
	@uv sync --dev

lock:
	@uv lock

data: setup
	@uv run kaggle datasets download --force --unzip -p $(DATA_DIR) $(KAGGLE_DATASET)

metadata: setup
	@uv run python scripts/metadata.py $(DATA_DIR)/marathon.csv $(PUBLIC_DIR)

review-names: setup
	@uv run python scripts/review_names.py $(DATA_DIR)/marathon.csv

links: setup
	@uv run python scripts/links.py $(PUBLIC_DIR)/latest_times.json $(PUBLIC_DIR)/best_times.json $(PUBLIC_DIR)/links.json

test: setup
	@uv run coverage run -m unittest discover -s tests -p 'test_*.py' -v
	@uv run coverage report

run:
	cd $(SITE_DIR) && npm run dev

build:
	cd $(SITE_DIR) && npm ci && npm run build

help:
	@echo "setup     - uv sync deps into .venv"
	@echo "lock      - refresh uv.lock"
	@echo "data      - download and unzip Kaggle dataset"
	@echo "metadata  - build the JSON files the site reads"
	@echo "review-names - list race names that look like venues"
	@echo "links     - build links.json"
	@echo "test      - run unit tests"
	@echo "run       - run site dev server"
	@echo "build     - build site into site/dist"

.PHONY: setup lock data metadata review-names links test run build help
