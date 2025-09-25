reproduce:
	python3 -m venv .venv && . .venv/bin/activate && pip install -q -r requirements.txt
	. .venv/bin/activate && python model/nav_model.py
	. .venv/bin/activate && pytest -q
vol:
	. .venv/bin/activate && PYTHONPATH=. python model/vol_sensitivity.py
corr:
	. .venv/bin/activate && pip install -q yfinance && PYTHONPATH=. python model/btc_asst_corr.py
