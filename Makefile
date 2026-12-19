.PHONY: lint test

lint:
	yamllint .
	ansible-lint

test:
	@mkdir -p tests/output
	@set -e; for f in tests/packages/verify_*.yml; do \
	  echo "==> $$f"; \
	  opt=""; case "$$f" in *checkmode*) opt="--check";; esac; \
	  ansible-playbook -i tests/packages/inventory.yml $$opt "$$f" > tests/output/last-test.log 2>&1 || { cat tests/output/last-test.log; echo "FAIL: $$f"; exit 1; }; \
	  tail -3 tests/output/last-test.log; \
	  case "$$f" in *noop*) grep -Eq "changed=0 .*failed=0" tests/output/last-test.log || { echo "FAIL: $$f hat etwas geändert"; exit 1; };; esac; \
	done
