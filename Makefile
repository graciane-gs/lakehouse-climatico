.PHONY: validate deploy run-full run-incremental app test

validate:
	databricks bundle validate -p lakehouse

deploy:
	databricks bundle deploy -p lakehouse

run-full:
	databricks bundle run pipeline_climatico -p lakehouse

run-incremental:
	databricks bundle run pipeline_climatico -p lakehouse --params extrair=nao

app:
	streamlit run app.py

test:
	pytest -v