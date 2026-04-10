.PHONY: pipeline 

DATE ?= 2026-03-31
IF_EXISTS ?= fail


pipeline:
	poetry run python -m src.pipeline --date $(DATE) --if_exists $(IF_EXISTS)
