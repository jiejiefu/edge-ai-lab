VENV_PY ?= $(CURDIR)/.venv/bin/python
PYTHON ?= $(shell if [ -x "$(VENV_PY)" ]; then echo "$(VENV_PY)"; else echo "python3"; fi)

.PHONY: help verify-notebooks save-notebooks figures solutions build clean

help:
	@echo "Available targets:"
	@echo "  make verify-notebooks   Execute all notebooks in curriculum/ (dry run)"
	@echo "  make save-notebooks     Execute and save outputs into .ipynb files for GitHub viewing"
	@echo "  make figures            Regenerate all advanced article figures in assets/"
	@echo "  make solutions          Regenerate all exercise solution figures in assets/solutions/"
	@echo "  make build              Build bilingual HTML/PDF via tools/build_series.sh"
	@echo "  make clean              Remove generated build/ artifacts"

verify-notebooks:
	"$(PYTHON)" tools/check_style.py
	"$(PYTHON)" tools/verify_notebooks.py

save-notebooks:
	"$(PYTHON)" tools/verify_notebooks.py --save

figures:
	for f in scripts/[01]*.py; do "$(PYTHON)" "$$f"; done

solutions:
	for f in solutions/[01]*.py; do "$(PYTHON)" "$$f"; done

build:
	PYTHON_BIN="$(PYTHON)" bash tools/build_series.sh

clean:
	rm -rf build/

site:
	python tools/build_pages.py
