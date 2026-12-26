CARTRIDGE ?= ../fonts/Cartridge.zip
export XDG_DATA_HOME := $(CURDIR)/.local/data
export XDG_CONFIG_HOME := $(CURDIR)/.local/config
CADDY ?= tools/caddy
PYTHON ?= python3
PORT ?= 8080
FLOOR_UPSTREAM ?= 127.0.0.1:3070
export PORT FLOOR_UPSTREAM CADDY
.PHONY: preview check font
preview:
	$(CADDY) run --config Caddyfile
check:
	$(CADDY) validate --config Caddyfile
	$(PYTHON) tests/browser.py
font:
	$(PYTHON) tools/font.py "$(CARTRIDGE)"
