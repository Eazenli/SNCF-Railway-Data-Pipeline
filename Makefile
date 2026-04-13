.PHONY: pipeline 

DATE ?= 2026-03-31
IF_EXISTS ?= fail
STORAGE ?= local
BUCKET ?= 

pipeline:
	poetry run python -m src.pipeline \
		--date $(DATE) \
		--if_exists $(IF_EXISTS) \
		--storage $(STORAGE) \
		$(if $(BUCKET),--bucket $(BUCKET))