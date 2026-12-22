.PHONY: verify lint test

verify: lint test

lint:
	ruff check .
	ruff format --check .

test:
	python -m pytest --cov=policy_reserve --cov-fail-under=80 -p no:cacheprovider

# drill 1797966149
