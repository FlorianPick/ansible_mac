.PHONY: lint test

lint:
	yamllint .
	ansible-lint

test:
	@mkdir -p tests/output
	@set -e; for f in tests/*/verify_*.yml; do \
	  echo "==> $$f"; \
	  opt=""; case "$$f" in *checkmode*) opt="--check";; esac; \
	  case "$$f" in tests/system/*wallpaper*) ;; tests/system/*) opt="$$opt --skip-tags system_privileged";; esac; \
	  case "$$f" in tests/ssh/*) opt="$$opt --skip-tags ssh_launchd_session,ssh_github";; esac; \
	  case "$$f" in tests/server/*switch_unprivileged*) ;; tests/server/*) opt="$$opt --skip-tags server_privileged";; esac; \
	  case "$$f" in *reset*) opt="$$opt --tags system_finder_reset";; esac; \
	  case "$$f" in *wallpaper_set*) opt="$$opt --tags system_wallpaper_set";; *wallpaper*) opt="$$opt --tags system_wallpaper_download";; esac; \
	  ansible-playbook -i "$$(dirname "$$f")/inventory.yml" $$opt "$$f" > tests/output/last-test.log 2>&1 || { cat tests/output/last-test.log; echo "FAIL: $$f"; exit 1; }; \
	  tail -3 tests/output/last-test.log; \
	  case "$$f" in *noop*) grep -Eq "changed=0 .*failed=0" tests/output/last-test.log || { echo "FAIL: $$f hat etwas geändert"; exit 1; };; esac; \
	done
