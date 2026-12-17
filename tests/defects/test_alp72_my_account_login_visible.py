#!/usr/bin/env python3
"""ALP-72: guest My Account login form must be inside main, above footer.

Legacy chilly-ui renders unified email-code panel (.csl-wrap) after
<footer> and removes Woo form, leaving heading-only main. Guard must
relocate panel into main, drop duplicate Login heading, unhide Woo
fallback, and QA gate must assert it.
"""
import pathlib, sys
root = pathlib.Path(__file__).parents[2]
guards = (root/'wp-content/plugins/chilly-premium-ui/includes/guards.php').read_text()
gate = (root/'scripts/qa_gate.mjs').read_text()
fails = []
for token in ['cpui_guard_login_panel_relocate', '.csl-wrap', '#csl-email',
              'woocommerce-account', 'appendChild', 'is_user_logged_in']:
    if token not in guards: fails.append(f'guard missing {token}')
# Relocation target must be main account container, not body/footer
if 'main .woocommerce' not in guards and "querySelector('main')" not in guards:
    fails.append('guard does not target main')
# Duplicate bare Login heading removal + Woo fallback unhide
if 'cpui-login-duplicate-heading' not in guards:
    fails.append('duplicate Login heading not handled')
if 'woocommerce-form-login' not in guards:
    fails.append('Woo login fallback not handled')
# QA gate assertion
for token in ['login-form-missing', 'login-form-outside-main', 'login-form-below-footer', '/my-account/']:
    if token not in gate: fails.append(f'qa_gate missing {token}')
print('FAIL', fails) if fails else print('alp72 my-account login visible PASS')
sys.exit(1 if fails else 0)
