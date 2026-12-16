.PHONY: build test demo grafico serve assets check clean
build:
	./bin/ara249 --version
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara249 demo
grafico:
	./bin/ara249 grafico assets/grafico.svg
serve:
	./bin/ara249 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara249 grafico /tmp/grafico-249.svg
	diff assets/grafico.svg /tmp/grafico-249.svg
	./bin/ara249 demo > /dev/null
	./bin/ara249 analisar exemplo/documento-exemplo.json > /dev/null
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
