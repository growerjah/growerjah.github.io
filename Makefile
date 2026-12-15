PORT ?= 8765

.PHONY: serve publish status legal

serve: ## Preview the site at http://localhost:$(PORT) (Ctrl+C to stop)
	@echo "http://localhost:$(PORT)"
	@python3 -m http.server $(PORT) --bind 127.0.0.1

APP_LEGAL ?= ../growerjahapp/assets/legal

legal: ## Rebuild legal/ from the app's texts (APP_LEGAL=path to assets/legal)
	@python3 scripts/build_legal.py $(APP_LEGAL) .

status: ## Show local changes and the GitHub Pages build status
	@git status -sb
	@gh api repos/growerjah/growerjah.github.io/pages --jq '"Pages: " + .status'

publish: ## Push committed changes; GitHub Pages republishes in about a minute
	@test -z "$$(git status --porcelain)" || { echo "Commit your changes first (git add -A && git commit -m ...)."; exit 1; }
	@git push origin main
	@echo "Publishing to https://growerjah.github.io (about 1 minute)."
