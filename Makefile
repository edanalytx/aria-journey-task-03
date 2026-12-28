# Data Science & ML starter. On Windows, run these from Git Bash (see README), or use the python commands shown.
# Add your own targets below (for example: describe, split, baseline, train, test-once).
PY ?= $(shell [ -x .venv/bin/python ] && echo .venv/bin/python || ([ -x .venv/Scripts/python.exe ] && echo .venv/Scripts/python.exe) || echo python3)

.PHONY: setup doctor data test baseline train

setup:            ## make a virtual environment and install the libraries
	python3 -m venv .venv || python -m venv .venv
	$(PY) -m pip install --upgrade pip
	$(PY) -m pip install -r requirements.txt

doctor:           ## check your laptop is ready, with the fix for anything missing
	$(PY) tools/doctor.py

data:             ## clean the plots and add soil, rain and yield
	$(PY) -m src.clean_plots

test:             ## run every test, the same way GitHub Actions does
	$(PY) .ttrp/run_tests.py

baseline:         ## split by season and score a simple yield rule
	$(PY) -m src.yield_rule

train:            ## compare two linear regressions and score the better one on 2025
	$(PY) -m src.train_model
	$(PY) -m src.harvest_plan
