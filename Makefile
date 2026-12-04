PYTHON ?= python3
VENV ?= .venv
PIP := $(VENV)/bin/pip
PY := $(VENV)/bin/python

.PHONY: bootstrap ingest-sample run-etl backfill benchmark build-kpis clean

bootstrap:
	$(PYTHON) -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

ingest-sample:
	$(PY) -m src.wasp_ingestion.ingest_raw \
		--input data/sample/raw_events.jsonl \
		--schema contracts/raw_events.schema.json \
		--output-root data/raw

run-etl:
	$(PY) -m src.wasp_pipeline.run_etl \
		--data-root data \
		--metrics-path metrics/baseline-latest.json \
		--history-path metrics/run-history.jsonl \
		--optimization-mode optimized

backfill:
	@if [ -z "$(START_DATE)" ] || [ -z "$(END_DATE)" ]; then \
		echo "Usage: make backfill START_DATE=YYYY-MM-DD END_DATE=YYYY-MM-DD"; \
		exit 1; \
	fi
	$(PY) -m src.wasp_pipeline.run_etl \
		--data-root data \
		--metrics-path metrics/baseline-latest.json \
		--history-path metrics/run-history.jsonl \
		--optimization-mode optimized \
		--start-date $(START_DATE) \
		--end-date $(END_DATE)

benchmark:
	$(PY) -m src.wasp_pipeline.benchmark \
		--project-root . \
		--rows 20000 \
		--partitions 4 \
		--output metrics/benchmark-m4.json

build-kpis:
	$(PY) -m src.wasp_pipeline.analytics \
		--data-root data \
		--output metrics/kpi-summary.json

clean:
	rm -rf $(VENV) data/raw data/bronze data/silver data/gold data/state data/benchmark metrics
