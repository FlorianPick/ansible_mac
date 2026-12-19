.PHONY: lint test

lint:
	yamllint .
	ansible-lint

test:
	@set -e; for f in tests/packages/verify_*.yml; do \
	  echo "==> $$f"; \
	  ansible-playbook -i tests/packages/inventory.yml "$$f"; \
	done
