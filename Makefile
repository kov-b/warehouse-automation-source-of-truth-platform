PYTHON ?= python3
VENV ?= .venv
PIP := $(VENV)/bin/pip
PY := $(VENV)/bin/python

.PHONY: bootstrap ingest-sample clean

bootstrap:
	$(PYTHON) -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

ingest-sample:
	$(PY) -m src.wasp_ingestion.ingest_raw \
		--input data/sample/raw_events.jsonl \
		--schema contracts/raw_events.schema.json \
		--output-root data/raw

clean:
	rm -rf $(VENV) data/raw
