PY ?= .venv/bin/python
PORT ?= 8511

venv:
	python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt

datos:
	$(PY) -c "from src.fuente import descargar_todo; [print(k, '->', v.name) for k, v in descargar_todo().items()]"

procesar:
	$(PY) -c "from src.transformar import construir; l, a = construir(); print(len(l), 'filas largas,', len(a), 'anios')"

informe: procesar
	$(PY) scripts/informe.py

dashboard: procesar
	$(PY) -m streamlit run app/dashboard.py --server.port $(PORT) --server.headless true

test:
	$(PY) -m pytest -q

todo: datos procesar informe test

.PHONY: venv datos procesar informe dashboard test todo
