"""Passwords and one-time tokens for DF_AUTH_MODE=accounts (FR-73, FR-74, FR-76).

Argon2id through argon2-cffi with its default parameters (RFC 9106 second recommendation: t=3, m=64 MiB, p=4).
A password is never logged, never echoed in an error and never stored except as its hash. Nothing here calls an
external service: the list of common passwords ships with the application (common_passwords.txt).
"""
from __future__ import annotations

import hashlib
import secrets
from functools import lru_cache
from pathlib import Path

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

from degron_footprint.errors import DomainError

MIN_LENGTH = 12
MAX_LENGTH = 256
COMMON = Path(__file__).with_name('common_passwords.txt')
KEYBOARD = ('qwertyuiopasdfghjklzxcvbnm', '1234567890', 'abcdefghijklmnopqrstuvwxyz')

_hasher = PasswordHasher()


@lru_cache(maxsize=1)
def common_passwords() -> frozenset[str]:
    return frozenset(line.strip().lower() for line in COMMON.read_text(encoding='utf-8').splitlines()
                     if line.strip() and not line.startswith('#'))


@lru_cache(maxsize=1)
def _dummy_hash() -> str:
    """Verified against when the address is unknown, so a failed sign-in costs the same either way (FR-75)."""
    return _hasher.hash(secrets.token_urlsafe(24))


def _weak(password: str, email: str, display_name: str) -> str | None:
    low = password.lower()
    if len(password) < MIN_LENGTH:
        return f'The password must have at least {MIN_LENGTH} characters.'
    if len(password) > MAX_LENGTH:
        return f'The password must have at most {MAX_LENGTH} characters.'
    if low in common_passwords():
        return 'This password is on the list of common passwords; choose another.'
    if len(set(low)) <= 2:
        return 'The password repeats one or two characters; choose another.'
    if any(low in row or low in row[::-1] for row in KEYBOARD):
        return 'The password is a run of keyboard letters or digits; choose another.'
    local = email.split('@', 1)[0].lower()
    if len(local) >= 4 and local in low:
        return 'The password must not contain the e-mail address.'
    name = display_name.strip().lower()
    if len(name) >= 4 and name in low:
        return 'The password must not contain the display name.'
    return None


def check_policy(password: object, email: str, display_name: str, field: str = 'password') -> str:
    """The password itself, or DomainError WEAK_PASSWORD (422). The message never repeats the password."""
    if not isinstance(password, str):
        raise DomainError('INVALID_REQUEST', f'"{field}" must be text.', 422, field)
    problem = _weak(password, email, display_name)
    if problem is not None:
        raise DomainError('WEAK_PASSWORD', problem, 422, field)
    return password


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(stored: str | None, password: str) -> bool:
    """True when `password` matches `stored`. With no stored hash the work is done against a dummy one."""
    try:
        return _hasher.verify(stored or _dummy_hash(), password) and stored is not None
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def needs_rehash(stored: str) -> bool:
    try:
        return _hasher.check_needs_rehash(stored)
    except InvalidHashError:
        return False


def new_token() -> str:
    """32 random bytes, URL-safe (43 characters): session cookies and e-mail links."""
    return secrets.token_urlsafe(32)


def token_hash(token: str) -> str:
    """What the database keeps of a token: its SHA-256. The token itself has 256 bits of entropy, so no salt."""
    return hashlib.sha256(token.encode('ascii', 'ignore')).hexdigest()
