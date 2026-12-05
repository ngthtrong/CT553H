"""SEC-06 / SEC-07: the packaged configurations keep their boundaries where they actually hold.

SEC-06 (security review of 22 Nov 2026): the admin endpoints (plan-system 4.2) answer clients whose address is inside
`DF_ADMIN_ALLOWED_NETWORKS`, which the compose file widens to the private ranges because the API sees the address of
the `web` container. That is sound only while the single published port is bound to loopback. The local profile
(`docker-compose.yml`) therefore publishes nothing beyond 127.0.0.1.

SEC-07 (block D, D8, 30 Nov 2026): the public demo is a separate overlay, `compose.public.yml`. It is the only place
with an internet-facing port (Caddy, 80/443), it refuses `/v1/admin*` before proxying, and it sets the accounts mode,
secure cookies, SMTP mail and no network lookups **literally**, so a missing variable in .env cannot open the
single-operator mode to the internet. These tests read the files, so they fail if an edit weakens any of that.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

APP = Path(__file__).resolve().parents[1]
COMPOSE = APP / 'docker-compose.yml'
PUBLIC = APP / 'compose.public.yml'
CADDYFILE = APP / 'deploy' / 'Caddyfile'
NGINX = APP / 'frontend' / 'nginx.conf'


@pytest.fixture(scope='module')
def compose() -> dict:
    return yaml.safe_load(COMPOSE.read_text(encoding='utf-8'))


@pytest.fixture(scope='module')
def public() -> dict:
    return yaml.safe_load(PUBLIC.read_text(encoding='utf-8'))


def published(services: dict) -> dict[str, list[str]]:
    """Ports each service publishes on every interface (anything not bound to 127.0.0.1)."""
    out: dict[str, list[str]] = {}
    for name, svc in (services or {}).items():
        for spec in svc.get('ports') or []:
            text = str(spec)
            if not text.startswith('127.0.0.1:'):
                out.setdefault(name, []).append(text)
    return out


# --- SEC-06: the local profile ------------------------------------------------------------------------------------

def test_sec06_the_local_profile_publishes_nothing_beyond_loopback(compose):
    assert published(compose['services']) == {}


def test_sec06_the_local_web_service_stays_bound_to_loopback(compose):
    web = compose['services']['web']
    assert all(str(p).startswith('127.0.0.1:') for p in web['ports'])


def test_sec06_the_api_and_the_database_publish_nothing(compose):
    for name in ('api', 'worker', 'db'):
        assert not (compose['services'][name].get('ports') or []), f'{name} must stay on the internal network'


def test_sec06_no_tls_proxy_in_the_local_file(compose):
    assert 'caddy' not in compose['services'], 'the public entry point belongs in compose.public.yml only'


# --- SEC-07: the public overlay -----------------------------------------------------------------------------------

def test_sec07_only_caddy_publishes_and_only_80_and_443(public, compose):
    merged = {**compose['services'], **public['services']}
    for name, svc in public['services'].items():                  # the overlay adds no port to another service
        if name != 'caddy':
            assert not svc.get('ports'), name
    assert published(merged) == {'caddy': ['80:80', '443:443']}


def test_sec07_accounts_mode_and_safe_values_are_literal(public):
    for name in ('api', 'worker'):
        env = public['services'][name]['environment']
        assert env['DF_AUTH_MODE'] == 'accounts', name
        assert str(env['DF_SESSION_SECURE']).lower() == 'true', name
        assert env['DF_MAIL_BACKEND'] == 'smtp', name
        assert str(env['DF_MAVEDB_FETCH']).lower() == 'false' and str(env['DF_ALPHAFOLD_FETCH']).lower() == 'false'
        assert env['DF_DEFAULT_MODEL_ID'] == '', 'the public default is the registry default (npz), not a setting'
        for key, value in env.items():                             # no secret written into the file
            if 'PASSWORD' in key:
                assert str(value).startswith('${'), key


def test_sec07_the_public_image_has_no_torch(public):
    assert str(public['services']['api']['build']['args']['WITH_LORA']) == '0'
    assert public['services']['api']['image'] == public['services']['worker']['image'] == 'degron-footprint/backend:public'


def test_sec07_caddy_refuses_the_admin_path_before_proxying_and_sends_the_headers():
    text = CADDYFILE.read_text(encoding='utf-8')
    code = '\n'.join(line for line in text.splitlines() if not line.strip().startswith('#'))
    assert re.search(r'handle /v1/admin\*\s*\{\s*respond [^\n]*403', code)
    assert code.index('handle /v1/admin*') < code.index('reverse_proxy web:8080')
    for header in ('Strict-Transport-Security', 'Permissions-Policy', 'X-Content-Type-Options', 'Referrer-Policy'):
        assert header in code, header
    assert 'max_size' in code
    assert re.search(r'^\s*log\b', code, re.M) is None, 'an access log would hold full URIs with their query'
    assert 'admin off' in code


def test_sec07_nginx_takes_the_client_address_only_from_the_docker_networks():
    text = NGINX.read_text(encoding='utf-8')
    trusted = re.findall(r'set_real_ip_from\s+([^;]+);', text)
    assert trusted and all(t.startswith(('172.16.', '10.', '192.168.')) for t in trusted)
    assert 'real_ip_header X-Forwarded-For;' in text


def test_local_stack_defaults_to_accounts_and_keeps_the_local_switch(compose):
    """2 Dec 2026 (Trọng): the standard local Docker stack runs in the accounts mode; the single-operator mode stays a
    named switch for tests and development, and the code default (Settings) is unchanged."""
    env = compose['x-backend-env']
    assert env['DF_AUTH_MODE'] == '${DF_AUTH_MODE:-accounts}'
    makefile = (APP / 'Makefile').read_text(encoding='utf-8')
    up = re.search(r'^docker-up up docker-up-accounts:.*\n\t(.*)$', makefile, re.M)
    assert up and 'DF_AUTH_MODE=accounts' in up.group(1)
    local = re.search(r'^docker-up-local:.*\n\t(.*)$', makefile, re.M)
    assert local and 'DF_AUTH_MODE=local' in local.group(1)
