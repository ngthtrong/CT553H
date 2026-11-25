"""SEC-06: the packaged configuration keeps the admin boundary where it actually holds.

Found by the security review of 22 Nov 2026. The admin endpoints (plan-system 4.2) answer clients whose address is
inside `DF_ADMIN_ALLOWED_NETWORKS`, which the compose file widens to the private ranges because the API sees the
address of the `web` container rather than the browser's. That is sound while the only published port is bound to
loopback, but it is **not** a boundary once a public reverse proxy stands in front: the API then sees `web`, `web`
sees the public proxy, and both are private addresses whoever the original client is — so the allow-list would admit
every request from the internet.

The boundary therefore lives at the edge: the `vps` profile refuses `/v1/admin*` before proxying. These tests read the
compose file, so they fail if a future edit removes the block or adds another public entry point without one.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

APP = Path(__file__).resolve().parents[1]
COMPOSE = APP / 'docker-compose.yml'


@pytest.fixture(scope='module')
def compose() -> dict:
    return yaml.safe_load(COMPOSE.read_text(encoding='utf-8'))


def _command(service: dict) -> str:
    cmd = service.get('command') or []
    return ' '.join(cmd) if isinstance(cmd, list) else str(cmd)


def public_services(compose: dict) -> dict[str, dict]:
    """Services publishing a port on every interface — anything not bound to 127.0.0.1."""
    out = {}
    for name, svc in (compose.get('services') or {}).items():
        for spec in svc.get('ports') or []:
            text = spec if isinstance(spec, str) else str(spec)
            if not text.startswith('127.0.0.1:'):
                out[name] = svc
    return out


def test_sec06_only_the_vps_proxy_publishes_a_public_port(compose):
    # If this list grows, the new service needs the same admin block and its own entry here.
    assert sorted(public_services(compose)) == ['caddy']


def test_sec06_every_public_entry_point_refuses_the_admin_path(compose):
    for name, svc in public_services(compose).items():
        cmd = _command(svc)
        assert '/v1/admin' in cmd, f'{name} publishes a public port without blocking /v1/admin'
        assert re.search(r'respond\s+@admin\s+403', cmd), f'{name} does not refuse /v1/admin with 403'
        # the refusal has to come before the proxy directive, or Caddy would hand the request on
        assert cmd.index('@admin path /v1/admin') < cmd.index('reverse_proxy'), f'{name} blocks too late'


def test_sec06_the_local_web_service_stays_bound_to_loopback(compose):
    web = compose['services']['web']
    assert all(str(p).startswith('127.0.0.1:') for p in web['ports'])


def test_sec06_the_api_and_the_database_publish_nothing(compose):
    for name in ('api', 'worker', 'db'):
        assert not (compose['services'][name].get('ports') or []), f'{name} must stay on the internal network'
