VAULT ?= $(HOME)/Documents/pei-notes
FORCE ?=
# asdf/pyenv shims exist on PATH but fail when no version is set, so pick one that runs.
PYTHON := $(shell for p in python3 /usr/bin/python3; do $$p -c '' >/dev/null 2>&1 && echo $$p && break; done)
SCRIPT = $(if $(PYTHON),$(PYTHON),$(error python3 is required (macOS: xcode-select --install))) scripts/obsidian_config.py

.DEFAULT_GOAL := all
.PHONY: all app install export check help

all: app install ## Install Obsidian if missing, then the configuration
	@echo ""
	@echo "Next: in Obsidian, 'Open folder as vault' -> $(VAULT)"
	@echo "Then accept 'Trust author and enable plugins', and set your Granola API key in its settings."

app: ## Install Obsidian with Homebrew (macOS) if it is missing
	@if [ "$$(uname)" != "Darwin" ]; then \
		echo "Install Obsidian from https://obsidian.md/download if you don't have it"; \
	elif [ -d /Applications/Obsidian.app ] || [ -d "$$HOME/Applications/Obsidian.app" ]; then \
		echo "Obsidian is already installed"; \
	elif command -v brew >/dev/null; then \
		brew install --cask obsidian; \
	else \
		echo "Homebrew not found: install Obsidian from https://obsidian.md/download"; \
	fi

install: check ## Copy the configuration into VAULT (backs up the previous one)
	@$(SCRIPT) install --vault "$(VAULT)" $(if $(FORCE),--force)

export: ## Update this repo from VAULT, without secrets
	@$(SCRIPT) export --vault "$(VAULT)"

check: ## Check that config/ is complete and has no secrets
	@$(SCRIPT) check

help: ## Show the available commands
	@grep -E '^[a-z]+:.*##' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  make %-9s %s\n", $$1, $$2}'
