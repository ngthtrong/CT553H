"""Input validation, in the order of api-spec.md §3. All failures raise DomainError with a stable code."""
from __future__ import annotations

import re
import unicodedata

from .constants import AA_INDEX, TILE_LEN, TILE_STEP
from .errors import DomainError

ACCESSION_RE = re.compile(r'^([OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9]([A-Z][A-Z0-9]{2}[0-9]){1,2})$')
MODEL_ID_RE = re.compile(r'^[a-z0-9][a-z0-9.\-]{1,63}$')


def _show(ch: str) -> str:
    """A single offending character, printable and bounded; never more of the input than this."""
    if ch.isascii() and ch.isprintable() and ch != ' ':
        return f"'{ch}'"
    return f'U+{ord(ch):04X}'


def find_control_char(value: str, *, allow_newlines: bool = False) -> tuple[int, str] | None:
    """The first control character of `value` as (1-based position, printable form), or None.

    A C0/C1 control character or a lone surrogate (Unicode categories Cc and Cs) has no place in a name, a label or
    a note, cannot be shown or exported safely, and PostgreSQL rejects a NUL byte in a text value outright - which
    would otherwise surface as a 503 from the database layer instead of a 422 naming the field (defect of
    23 Nov 2026). With allow_newlines a line feed and a tab are permitted, and nothing else.
    """
    for i, ch in enumerate(value, 1):
        if allow_newlines and ch in '\n\t':
            continue
        if unicodedata.category(ch) in ('Cc', 'Cs'):
            return i, _show(ch)
    return None


def check_text(value: str, field: str, *, label: str | None = None, code: str = 'INVALID_REQUEST',
               allow_newlines: bool = False) -> str:
    """Refuse control characters in client-supplied text, before it reaches the database.

    Characters only: the caller keeps its own type and length rules (see find_control_char for the reason).
    """
    found = find_control_char(value, allow_newlines=allow_newlines)
    if found is not None:
        shown = label if label is not None else f'"{field}"'
        raise DomainError(code, f'{shown} must not contain control characters; position {found[0]} holds '
                          f'{found[1]}.', 422, field)
    return value


def ascii_upper(text: str) -> str | None:
    """`text` upper-cased, or None when it holds anything but ASCII.

    `str.upper()` maps some non-ASCII letters onto ASCII ones (`ı` -> `I`, `ſ` -> `S`) and others onto two letters
    (`ß` -> `SS`, `ﬀ` -> `FF`). Upper-casing before checking therefore accepted a mistyped character as an amino acid
    and, in a whole protein, silently shifted every later coordinate by one. Found by the property tests of
    29 Nov 2026 (PROP-02); every path that upper-cases a sequence goes through this check first.
    """
    return text.upper() if text.isascii() else None


def normalize_sequence(raw: object) -> str:
    """Trim, require ASCII, upper-case, then require exactly 28 standard amino acids."""
    if not isinstance(raw, str):
        raise DomainError('INVALID_REQUEST', 'The sequence must be a string.', 422, 'sequence')
    stripped = raw.strip()
    if len(stripped) != TILE_LEN:
        raise DomainError('INVALID_LENGTH',
                          f'The sequence must have exactly {TILE_LEN} amino acids; it has {len(stripped)}.',
                          422, 'sequence')
    for i, ch in enumerate(stripped, 1):
        if not ch.isascii() or ch.upper() not in AA_INDEX:
            raise DomainError(
                'INVALID_CHARACTER',
                f'Position {i} holds {_show(ch)}, which is not one of the 20 standard amino acids '
                '(A C D E F G H I K L M N P Q R S T V W Y).', 422, 'sequence')
    return stripped.upper()


def check_accession(raw: object, field: str = 'uniprot_id') -> str:
    if not isinstance(raw, str) or not ACCESSION_RE.fullmatch(raw):
        raise DomainError('INVALID_REQUEST', 'The UniProt accession has an invalid format (for example P60484).',
                          422, field)
    return raw


def n_tiles(length: int) -> int:
    """Number of full 28-residue windows with step 23 (db-design §3.1)."""
    return 0 if length < TILE_LEN else (length - TILE_LEN) // TILE_STEP + 1


def tile_bounds(tile_index: int) -> tuple[int, int]:
    start = (tile_index - 1) * TILE_STEP + 1
    return start, start + TILE_LEN - 1


def tile_sequence(protein_seq: str, tile_index: int) -> str | None:
    start = (tile_index - 1) * TILE_STEP
    s = protein_seq[start:start + TILE_LEN]
    return s if tile_index >= 1 and len(s) == TILE_LEN else None


def is_scorable(seq: str) -> bool:
    return len(seq) == TILE_LEN and all(c in AA_INDEX for c in seq)


def check_tile_index(value: object, n_max: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise DomainError('INVALID_REQUEST', 'tile_index must be an integer.', 422, 'tile_index')
    if value < 1 or value > n_max:
        if n_max == 0:
            msg = f'This protein is shorter than {TILE_LEN} residues and has no tile.'
        else:
            msg = f'tile_index must be between 1 and {n_max} for this protein.'
        raise DomainError('TILE_OUT_OF_RANGE', msg, 422, 'tile_index')
    return value
