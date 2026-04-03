.PHONY: pipeline 

DATE ?= 2026-03-31

pipeline:
	poetry run python -m src.pipeline --date $(DATE)
