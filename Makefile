.PHONY: install test demo dashboard architecture clean

install:
	python -m pip install -e ".[dev,dashboard,api]"

test:
	pytest

demo:
	factorymesh simulate --count 240 --scenario scrap_spike --output data/events.jsonl --incidents-output data/incidents.json
	factorymesh triage data/events.jsonl --output reports/triage_report.json --markdown reports/triage_report.md
	factorymesh dashboard --events data/events.jsonl --triage reports/triage_report.json --output reports/dashboard.html
	factorymesh architecture --output reports/architecture.html

dashboard:
	factorymesh dashboard --events data/events.jsonl --triage reports/triage_report.json --output reports/dashboard.html

architecture:
	factorymesh architecture --output reports/architecture.html

clean:
	rm -f data/*.jsonl data/*.json reports/*.html reports/*.json reports/*.md
