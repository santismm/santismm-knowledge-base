.PHONY: all validate generate clean

all: validate generate

validate:
	python3 scripts/validate.py

generate:
	python3 scripts/generate.py

clean:
	rm -rf generated site
