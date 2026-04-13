# For LOCAL solution: only 'make pipeline'
# For S3 solution: 'make upload_raw_to_s3' then 'make pipeline STORAGE=s3'
.PHONY: pipeline 

DATE ?= 2026-03-31
IF_EXISTS ?= fail
STORAGE ?= local
BUCKET ?= $(shell terraform -chdir=terraform/aws output -raw bucket_name)

upload_raw_to_s3:
	poetry run python -m ingestion.upload_files_to_s3 \
		--bucket $(BUCKET) \
		--date $(DATE) 

pipeline:

	poetry run python -m src.pipeline \
		--date $(DATE) \
		--if_exists $(IF_EXISTS) \
		--storage $(STORAGE) \
		$(if $(BUCKET),--bucket $(BUCKET))