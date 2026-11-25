#!/usr/bin/env python3
"""PreToolUse guard for CT553H (plan-system tip A-4: a rule that must hold belongs in a hook, not only in CLAUDE.md).

Refuses three classes of edit that the project's own rules forbid:

* `data/raw/`  — downloaded source data. The provenance ledger (`data/README.md`) pins a SHA-256 for every file, so
  editing one in place would make the recorded hash a lie (R-6, and the rule that downloaded data is untrusted input).
* `output/official/` — campaign artefacts of the research runs. They are evidence for dated records; a run rewrites
  them, a text edit does not (CLAUDE.md, `local-runner.md`).
* Anything that sets the **serving model** from code, a test or `.env` — R-8 and CON-9: the default model is a
  configuration with a decision record behind it, and no test may change it to make a result fit. Comments and log
  messages that merely name the variable are allowed, which is why this looks for an assignment.

Reads the hook payload on stdin and prints a deny decision when a rule matches. Anything unexpected is allowed: a
guard that crashes must not stop work.
"""
from __future__ import annotations

import json
import re
import sys

# A path is judged after normalising separators; the match is on the repository-relative part.
BLOCKED_DIRS = (
    ('data/raw/', 'data/raw/ holds downloaded source data whose SHA-256 is pinned in data/README.md. '
                  'Re-run the ETL or the download script instead of editing a file in place.'),
    ('output/official/', 'output/official/ holds campaign artefacts that are evidence for dated records. '
                         'Produce them by running the campaign, never by editing them.'),
)

# Assignments that would move the serving model. A bare mention (comment, log line, documentation) is fine.
SERVING_ASSIGNMENT = re.compile(
    r"""(?x)
    (?: DF_DEFAULT_MODEL_ID \s* [:=] \s* (?!\$\{|["']?\s*$)        # VAR=value, but not ${...} or empty
      | setenv \s* \( \s* ["']DF_DEFAULT_MODEL_ID["']               # monkeypatch.setenv('DF_DEFAULT_MODEL_ID', ...)
      | environ \s* (?:\[|\.get\w*\s*\() \s* ["']DF_DEFAULT_MODEL_ID["'] \s* \]? \s* =   # os.environ[...] = ...
      | default_model_id \s* : \s* str \s* \| \s* None \s* = \s* ["'][^"']+["']           # config.py default
    )
    """
)
CODE_SUFFIXES = ('.py', '.ts', '.tsx', '.cmd', '.sh')


def deny(reason: str) -> None:
    json.dump({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                                      'permissionDecisionReason': reason}}, sys.stdout)
    sys.exit(0)


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return
    ti = payload.get('tool_input') or {}
    path = str(ti.get('file_path') or ti.get('notebook_path') or '')
    if not path:
        return
    rel = path.replace('\\', '/')

    for prefix, why in BLOCKED_DIRS:
        if f'/{prefix}' in rel or rel.startswith(prefix):
            deny(f'Blocked by the project hook: {why}')

    # the text this call would put into the file
    parts = [str(ti.get('content') or ''), str(ti.get('new_string') or ''), str(ti.get('new_source') or '')]
    for e in ti.get('edits') or []:
        if isinstance(e, dict):
            parts.append(str(e.get('new_string') or ''))
    new_text = '\n'.join(p for p in parts if p)

    if rel.endswith('/system/app/.env') or rel.endswith('/.env'):
        deny('Blocked by the project hook: .env is the operator\'s serving configuration. '
             'Changing the default model, the thread count or the LoRA merge flag is the author\'s decision '
             '(plan-system R-8, CON-9); propose the change instead of writing the file.')

    if new_text and rel.endswith(CODE_SUFFIXES) and SERVING_ASSIGNMENT.search(new_text):
        deny('Blocked by the project hook: this edit sets DF_DEFAULT_MODEL_ID from code or a test. '
             'The serving model is a configuration with a decision record behind it (plan-system R-8, CON-9, '
             'system/serving-policy.md); a test must not change it to make a result fit. Pass the model id through '
             'the request or the compose environment of a one-off measurement instead.')


if __name__ == '__main__':
    main()
