#!/usr/bin/env python3
"""Record which number macros, labels and citation keys the thesis source uses (read-only).

Run before an editing round to save a baseline, and with --compare afterwards to list
what disappeared or appeared. A macro that disappears may be a result that was deleted,
so every disappearance needs a reason in the validation record.

    python3 report/scripts/snapshot_report_state.py --out report/state-before-review-fixes.json
    python3 report/scripts/snapshot_report_state.py --compare report/state-before-review-fixes.json

Only the standard library is used. Comments (%) are ignored; the macro values themselves
are read from the generated assets/ch4/*-numbers.tex and numbers.tex files.
"""
from pathlib import Path
import argparse
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ['chapters', 'appendices', 'frontmatter']
GENERATED = ['assets/ch4', 'assets/figures']
MACRO_DEF = re.compile(r'\\(?:newcommand|providecommand|renewcommand)\{\\(n[A-Za-z]+)\}\{((?:[^{}]|\{[^{}]*\})*)\}')
MACRO_USE = re.compile(r'\\(n[A-Z][A-Za-z]*)')
LABEL = re.compile(r'\\label\{([^}]+)\}')
CITE = re.compile(r'\\(?:text|paren|foot|auto)?cite[tp]?\*?(?:\[[^\]]*\])*\{([^}]*)\}')
INPUT = re.compile(r'\\(?:input|include)\{([^}]+)\}')


def strip_comments(text):
    return '\n'.join(re.sub(r'(?<!\\)%.*', '', line) for line in text.splitlines())


def tex_files():
    for folder in SOURCES:
        yield from sorted((ROOT / folder).rglob('*.tex'))


def macro_values():
    values = {}
    for folder in GENERATED:
        for path in sorted((ROOT / folder).glob('*.tex')):
            for name, value in MACRO_DEF.findall(path.read_text(encoding='utf-8')):
                values[name] = value
    return values


def included_from_main():
    """Files reachable from main.tex through \\input/\\include (approximate, one level of nesting per file)."""
    seen, todo = set(), ['main.tex']
    while todo:
        rel = todo.pop()
        path = ROOT / (rel if rel.endswith('.tex') else rel + '.tex')
        if path in seen or not path.exists():
            continue
        seen.add(path)
        for target in INPUT.findall(strip_comments(path.read_text(encoding='utf-8'))):
            todo.append(target)
    return seen


def float_counts():
    counts = {}
    for kind, ext in (('figures', 'lof'), ('tables', 'lot')):
        path = ROOT / 'build' / 'content' / f'content.{ext}'
        counts[kind] = path.read_text(encoding='utf-8').count('\\contentsline') if path.exists() else None
    return counts


def snapshot():
    used_files = included_from_main()
    per_file, labels, cites = {}, set(), set()
    for path in tex_files():
        text = strip_comments(path.read_text(encoding='utf-8'))
        rel = str(path.relative_to(ROOT))
        macros = sorted(set(MACRO_USE.findall(text)))
        if path in used_files:
            per_file[rel] = macros
        labels |= set(LABEL.findall(text))
        for group in CITE.findall(text):
            cites |= {k.strip() for k in group.split(',') if k.strip()}
    # tables generated under assets/ch4 also carry macros and labels that reach the PDF
    for path in sorted(used_files):
        rel = str(path.relative_to(ROOT))
        if rel.startswith('assets/'):
            text = strip_comments(path.read_text(encoding='utf-8'))
            per_file[rel] = sorted(set(MACRO_USE.findall(text)))
            labels |= set(LABEL.findall(text))
    values = macro_values()
    used = sorted({m for ms in per_file.values() for m in ms if m in values})
    return {
        'macros_used': used,
        'macro_values': {m: values[m] for m in used},
        'macros_per_file': per_file,
        'labels': sorted(labels),
        'cite_keys': sorted(cites),
        'floats': float_counts(),
    }


def compare(old, new):
    def diff(key):
        a, b = set(old[key]), set(new[key])
        return sorted(a - b), sorted(b - a)
    report = {}
    for key in ('macros_used', 'labels', 'cite_keys'):
        gone, added = diff(key)
        report[key] = {'removed': gone, 'added': added}
    changed = {m: [old['macro_values'][m], new['macro_values'][m]]
               for m in set(old['macro_values']) & set(new['macro_values'])
               if old['macro_values'][m] != new['macro_values'][m]}
    report['macro_values_changed'] = dict(sorted(changed.items()))
    report['floats'] = {'before': old.get('floats'), 'after': new.get('floats')}
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--out', help='write the snapshot to this JSON file')
    ap.add_argument('--compare', help='compare the current state with this snapshot')
    ap.add_argument('--json', help='with --compare, write the comparison to this JSON file')
    args = ap.parse_args()
    current = snapshot()
    if args.out:
        Path(args.out).write_text(json.dumps(current, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
        print(f"saved {len(current['macros_used'])} macros, {len(current['labels'])} labels, "
              f"{len(current['cite_keys'])} cite keys, floats {current['floats']}")
    if args.compare:
        old = json.loads(Path(args.compare).read_text(encoding='utf-8'))
        rep = compare(old, current)
        for key in ('macros_used', 'labels', 'cite_keys'):
            print(f"{key}: removed {len(rep[key]['removed'])}, added {len(rep[key]['added'])}")
            for name in rep[key]['removed']:
                print(f"  - {name}")
            for name in rep[key]['added']:
                print(f"  + {name}")
        print(f"macro values changed: {len(rep['macro_values_changed'])}")
        for name, (a, b) in rep['macro_values_changed'].items():
            print(f"  ~ {name}: {a} -> {b}")
        print(f"floats: {rep['floats']['before']} -> {rep['floats']['after']}")
        if args.json:
            Path(args.json).write_text(json.dumps(rep, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    if not args.out and not args.compare:
        json.dump(current, sys.stdout, indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
