.PHONY: build verify
build:
	python3 scripts/build.py

verify:
	python3 scripts/build.py --check
	python3 scripts/verify.py
	python3 -m unittest discover -s tests
	node --check assets/course.js
	node --test scripts/tracker.test.cjs
