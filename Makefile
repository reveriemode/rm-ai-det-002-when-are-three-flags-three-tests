.PHONY: setup test lint sanity verify figures paper

setup:
	uv sync --extra dev

test:
	uv run pytest -q

lint:
	uv run ruff check src scripts tests

sanity:
	uv run python scripts/00_sanity.py

verify:
	uv run python scripts/05_verify_paper_tables.py

figures:
	uv run python scripts/04_make_figures.py --config configs/main_study.json

paper:
	cd paper && tectonic main.tex
