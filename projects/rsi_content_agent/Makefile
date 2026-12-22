.PHONY: run test build
run:
	cd ../.. && .venv/Scripts/python.exe -m projects.rsi_content_agent.apps.api.main
test:
	cd ../.. && .venv/Scripts/python.exe -m pytest projects/rsi_content_agent/tests -q
build:
	cd apps/ui && npm run build
