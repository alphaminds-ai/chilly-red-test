#!/usr/bin/env python3
"""SPEC-061 supplier secrets wiring: names only, fail-closed, dry-run ON.

Static + behavioural checks. Behavioural checks import only the new
scripts/supplier_secrets_deploy.py from this repository and use synthetic
placeholder values constructed at runtime (never real credentials).
"""
import importlib.util
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(os.environ.get("CHILLY_TEST_ROOT") or pathlib.Path(__file__).resolve().parents[2])
fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


def read(rel):
    p = ROOT / rel
    return p.read_text(errors="ignore") if p.exists() else ""


NAMES = [
    "ESIMACCESS_API_KEY",
    "ESIMACCESS_API_SECRET",
    "MULTIBYTE_API_TOKEN",
    "QUADCELL_API_KEY",
    "NOWPAYMENTS_API_KEY",
    "NOWPAYMENTS_IPN_SECRET",
    "FTP_HOST",
    "FTP_USERNAME",
    "FTP_PASSWORD",
    "FTP_SERVER_DIR",
]
SUPPLIER_NAMES = NAMES[:6]

# --- manifest: names only, staging scope, dry-run, caps, rotation ----------
manifest_raw = read("config/supplier-secrets.manifest.json")
check(bool(manifest_raw), "config/supplier-secrets.manifest.json missing")
manifest = {}
try:
    manifest = json.loads(manifest_raw) if manifest_raw else {}
except Exception as exc:  # noqa: BLE001
    fails.append(f"manifest is not valid JSON: {exc}")
entries = {e.get("name"): e for e in manifest.get("secrets", []) if isinstance(e, dict)}
for name in NAMES:
    check(name in entries, f"manifest missing {name}")
    if name in entries:
        e = entries[name]
        check("value" not in e, f"manifest {name} must not carry a value field")
        check(e.get("environment") == "staging", f"manifest {name} environment must be staging")
        check(bool(e.get("rotation")), f"manifest {name} rotation note missing")
        check(bool(e.get("capability_cap")), f"manifest {name} capability cap missing")
check(manifest.get("dry_run_default") is True, "manifest dry_run_default must be true")
check(manifest.get("private_config_dir_variable") == "STAGING_PRIVATE_CONFIG_DIR",
      "manifest must name STAGING_PRIVATE_CONFIG_DIR variable")
check(manifest.get("private_config_enabled_variable") == "STAGING_SUPPLIER_SECRETS_ENABLED",
      "manifest must name STAGING_SUPPLIER_SECRETS_ENABLED variable")

# --- spec + docs -------------------------------------------------------------
spec = read("specs/061-supplier-secrets-wiring.md")
check(bool(spec), "specs/061-supplier-secrets-wiring.md missing")
for token in NAMES + ["STAGING_PRIVATE_CONFIG_DIR", "dry-run", "fork",
                      "public_html", "IP allowlist", "rotation", "redeploy",
                      "read-only", "mock"]:
    check(token.lower() in spec.lower(), f"spec missing {token}")
doc = read("docs/SUPPLIER-SECRETS.md")
check(bool(doc), "docs/SUPPLIER-SECRETS.md missing")
for token in NAMES + ["STAGING_PRIVATE_CONFIG_DIR", "STAGING_SUPPLIER_SECRETS_ENABLED",
                      "outside public_html", "fail-closed", "presence",
                      "IP allowlist", "rotation", "redeploy", "dry-run"]:
    check(token.lower() in doc.lower(), f"docs/SUPPLIER-SECRETS.md missing {token}")

# --- deploy workflow: staging env, main/manual only, no fork PR -------------
deploy = read(".github/workflows/deploy.yml")
check("environment:" in deploy and "name: staging" in deploy,
      "deploy must use the staging environment")
check("pull_request" not in deploy, "deploy must not trigger on pull_request (fork PRs get no secrets)")
check("pull_request_target" not in deploy, "deploy must not use pull_request_target")
check("github.repository == 'alphaminds-ai/chilly-red-test'" in deploy,
      "deploy job must guard on the canonical repository (fork guard)")
check("github.ref == 'refs/heads/main'" in deploy,
      "deploy job must guard on refs/heads/main (manual dispatch of other refs gets no secrets)")
for name in SUPPLIER_NAMES:
    check(f"secrets.{name}" in deploy, f"deploy must map secrets.{name} by name")
check("vars.STAGING_PRIVATE_CONFIG_DIR" in deploy, "deploy must read vars.STAGING_PRIVATE_CONFIG_DIR")
check("vars.STAGING_SUPPLIER_SECRETS_ENABLED" in deploy,
      "deploy must read vars.STAGING_SUPPLIER_SECRETS_ENABLED")
check("scripts/supplier_secrets_deploy.py" in deploy, "deploy must run the fail-closed script")
check("upload-artifact" in deploy and "supplier" not in deploy.split("upload-artifact")[1].split("path:")[1].splitlines()[0],
      "no supplier config may be uploaded as an artifact")

# --- CI runs this test --------------------------------------------------------
ci = read(".github/workflows/ci.yml")
check("tests/security/test_supplier_secrets_wiring.py" in ci,
      "ci.yml quality job must run the supplier secrets wiring test")
check("test_supplier_secrets_wiring" in read("tests/run.py"),
      "tests/run.py must wire the supplier secrets wiring test")

# --- WordPress reader mu-plugin ----------------------------------------------
reader = read("wp-content/mu-plugins/chilly-supplier-secrets.php")
check(bool(reader), "wp-content/mu-plugins/chilly-supplier-secrets.php missing")
for token in ["chilly_secret(", "chilly_supplier_secrets_presence",
              "chilly_supplier_dry_run", "CHILLY_PRIVATE_CONFIG_FILE",
              "dirname(ABSPATH)", "get_option", "getenv"]:
    check(token in reader, f"reader missing {token}")
for banned in ["register_rest_route", "wp_ajax_", "add_shortcode", "echo"]:
    check(banned not in reader, f"reader must not expose secrets via {banned}")

# --- deploy script behaviour ---------------------------------------------------
script_path = ROOT / "scripts/supplier_secrets_deploy.py"
check(script_path.exists(), "scripts/supplier_secrets_deploy.py missing")
if script_path.exists():
    spec_mod = importlib.util.spec_from_file_location("supplier_secrets_deploy", script_path)
    mod = importlib.util.module_from_spec(spec_mod)
    spec_mod.loader.exec_module(mod)

    placeholder = "placeholder-" + "x" * 8  # synthetic, not a credential
    env = {name: placeholder for name in SUPPLIER_NAMES}
    presence = mod.presence_report(env)
    check(all(presence.get(n) is True for n in SUPPLIER_NAMES),
          "presence_report must report present names as True")
    check(placeholder not in json.dumps(presence),
          "presence_report must never contain a value")
    check(mod.presence_report({}).get("MULTIBYTE_API_TOKEN") is False,
          "presence_report must report absent names as False")

    # Fail-closed target validation: wp-content / public_html / traversal refused.
    for bad in ["./", "./wp-content/", "/home/user/public_html/test/wp-content",
                "/home/user/public_html/.chilly-private", "../.chilly-private",
                "/home/user/.chilly-private/../public_html", "", "relative/dir"]:
        try:
            mod.validate_private_dir(bad)
            fails.append(f"validate_private_dir must refuse {bad!r}")
        except Exception:  # noqa: BLE001 - any refusal is fail-closed
            pass
    check(mod.validate_private_dir("/home/user/.chilly-private") == "/home/user/.chilly-private",
          "validate_private_dir must accept an absolute dir outside public_html")

    # Event guard: PR/fork/other-ref refused, main push + manual main allowed.
    for event, ref, repo in [("pull_request", "refs/pull/1/merge", "alphaminds-ai/chilly-red-test"),
                             ("pull_request_target", "refs/heads/main", "alphaminds-ai/chilly-red-test"),
                             ("push", "refs/heads/feature", "alphaminds-ai/chilly-red-test"),
                             ("workflow_dispatch", "refs/heads/feature", "alphaminds-ai/chilly-red-test"),
                             ("push", "refs/heads/main", "someone/fork")]:
        try:
            mod.validate_event(event, ref, repo)
            fails.append(f"validate_event must refuse {event} {ref} {repo}")
        except Exception:  # noqa: BLE001
            pass
    mod.validate_event("push", "refs/heads/main", "alphaminds-ai/chilly-red-test")
    mod.validate_event("workflow_dispatch", "refs/heads/main", "alphaminds-ai/chilly-red-test")

    # Generated PHP config: ABSPATH guard, values escaped, dry-run ON default.
    php = mod.render_php_config(env)
    check("ABSPATH" in php and "return" in php, "rendered config must guard direct access and return an array")
    check("'CHILLY_DRY_RUN' => '1'" in php, "rendered config must default dry-run ON")
    tricky = dict(env)
    tricky["QUADCELL_API_KEY"] = "a'b\\c"
    php2 = mod.render_php_config(tricky)
    check("a\\'b\\\\c" in php2, "rendered config must escape quotes/backslashes in values")

    # Only present secrets are copied; absent names are omitted, not blanked.
    partial = mod.render_php_config({"MULTIBYTE_API_TOKEN": placeholder})
    check("MULTIBYTE_API_TOKEN" in partial and "QUADCELL_API_KEY" not in partial,
          "rendered config must include only present secrets")

print("FAIL", fails) if fails else print("supplier secrets wiring checks pass")
sys.exit(1 if fails else 0)
