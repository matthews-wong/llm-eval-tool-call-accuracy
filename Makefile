.PHONY: test validate

test:
	python3 -m unittest discover -s tests -t .

validate: test
	python3 -m toolcalls fixtures/cases.json fixtures/runs.json
