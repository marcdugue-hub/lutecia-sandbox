PYTHON ?= .venv/bin/python

.PHONY: install seed run check

install:  ## Crée l'environnement virtuel et installe les dépendances
	python3 -m venv .venv
	$(PYTHON) -m pip install -r requirements.txt

seed:  ## Reconstruit data/lutecia.db (dates recalées sur aujourd'hui)
	$(PYTHON) tools/seed.py

run:  ## Lance le site et l'API sur http://127.0.0.1:8000
	$(PYTHON) -m uvicorn backend.app.main:app --reload --port 8000

check:  ## Vérifie la cohérence du plan de données
	cd tools && ../$(PYTHON) plan.py
