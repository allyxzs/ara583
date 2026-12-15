.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara583 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara583 demo

grafico:
	./bin/ara583 grafico assets/grafico.svg

serve:
	./bin/ara583 serve

assets:
	python3 tools/make_assets.py
	./bin/ara583 grafico assets/grafico.svg

check: test
	./bin/ara583 demo > /dev/null
	./bin/ara583 plantao exemplo/plantao.json > /dev/null
	./bin/ara583 grafico /tmp/grafico-583.svg
	diff assets/grafico.svg /tmp/grafico-583.svg

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
