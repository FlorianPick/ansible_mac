.PHONY: lint test

lint:
	yamllint .
	ansible-lint

test:
	@set -e; for f in tests/packages/verify_*.yml; do \
	  echo "==> $$f"; \
	  ansible-playbook -i tests/packages/inventory.yml "$$f" > .superpowers/last-test.log 2>&1 || { cat .superpowers/last-test.log; echo "FAIL: $$f"; exit 1; }; \
	  tail -3 .superpowers/last-test.log; \
	  case "$$f" in *noop*) grep -Eq "changed=0 .*failed=0" .superpowers/last-test.log || { echo "FAIL: $$f hat etwas geändert"; exit 1; };; esac; \
	done
