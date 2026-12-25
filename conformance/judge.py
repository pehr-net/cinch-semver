"""Judge this library's answers. No official SemVer suite exists, so each answer is held against
what can speak to it (README, "Conformance"):

  the specification's own regular expression   which texts are versions
  its precedence examples                      which of two versions comes first
  node-semver's fixtures                       the same two, on npm's cases
  python-semver                                the same two, on every text it takes
  the Rust crate                               every answer, requirements and messages included

    judge.py questions SOURCES CORPUS          write the questions
    judge.py judge SOURCES CORPUS OURS CRATE RESULT   compare the answers and write the counts to
                                               RESULT; exit 1 on any difference
SOURCES holds the upstreams at upstream.json's pins (steps/fetch.sh). PYTHONPATH names python-semver's.
"""
import datetime
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus  # noqa: E402

SUITE = ('generated versions and requirements, and the examples of the specification and npm, held against the Rust '
         'crate semver 1.0.28; requirements are judged only by that crate, which this port follows')
SEED, COUNT, MORE = 20261225, 20000, 4000
TOP = 2**64 - 1


def spec(sources):
    text = (sources / 'specification/semver.md').read_text()
    pattern = re.compile(next(ln for ln in text.splitlines() if ln.startswith('^(?P<major>')), re.ASCII)
    chains = []
    # Item 11: "Example: 1.0.0 < 2.0.0 < 2.1.0 < 2.1.1." and the two after it, wrapped across lines.
    for m in re.finditer(r'Example: (1\.0\.0[^:]*?<[^:]*?)\.\s*\n\n?', text):
        chains.append(re.findall(r'\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]*[0-9A-Za-z])?', m[1]))
    if len(chains) != 3:
        sys.exit(f'semver.md: {len(chains)} precedence examples found, not 3')
    return pattern, [(a, b) for c in chains for a, b in zip(c, c[1:])]


def node(sources):
    """npm's strict cases: pairs with the greater first, and versions with their parts."""
    fix = sources / 'node-semver/test/fixtures'
    pairs = re.findall(r"^  \['([^']*)', '([^']*)'(?:, \{(?: loose: false )?\})?\],", (fix / 'comparisons.js').read_text(), re.M)
    whole = re.findall(r"^  \['(\d[^']*)', \d+,", (fix / 'valid-versions.js').read_text(), re.M)
    if len(pairs) < 15 or len(whole) < 15:
        sys.exit(f'node-semver fixtures: {len(pairs)} pairs and {len(whole)} versions read, fewer than expected')
    return pairs, whole


def fixed(sources):
    """The questions with a known answer: (question, precedence or None)."""
    pattern, chain = spec(sources)
    pairs, whole = node(sources)
    return ([(('C', a, b), '<') for a, b in chain] + [(('C', a, b), '>') for a, b in pairs]
            + [(('V', v), None) for v in whole])


def write(sources, out):
    asked = [q for q, _ in fixed(sources)] + list(corpus.questions(SEED, COUNT)) + list(corpus.more(SEED, MORE))
    # str.splitlines and Rust's lines() cut in different places; only \n ends a question.
    out.write_bytes('\n'.join('\t'.join(q) for q in asked).encode() + b'\n')
    print(f'{len(asked)} questions')


def fits(m):
    return all(int(m[k]) <= TOP for k in ('major', 'minor', 'patch'))


def judge(sources, asked, ours, crate, result):
    from semver import Version
    pattern, _ = spec(sources)
    known = fixed(sources)
    lines = [f.read_bytes().decode().split('\n')[:-1] for f in (asked, ours, crate)]
    if len({len(x) for x in lines}) != 1:
        sys.exit(f'questions, our answers, the crate\'s: {[len(x) for x in lines]} lines')
    seen, wrong, beyond, shown = Counter(), Counter(), Counter(), 0

    def hold(who, ok, *said):
        nonlocal shown
        seen[who] += 1
        if not ok:
            wrong[who] += 1
            if (shown := shown + 1) <= 40:
                print('DIFFERS', who, *map(repr, said))

    for i, (q, a, c) in enumerate(zip(*lines)):
        kind, *texts = q.split('\t')
        if kind != 'K':
            hold('Rust crate, ' + {'V': 'versions', 'C': 'order', 'R': 'requirements', 'M': 'matching', 'E': 'equal requirements',
                                   'F': 'a version changed', 'P': 'a version changed', 'B': 'a version changed'}[kind], a == c, q, a, c)
        if i < len(known):
            want = known[i][1]
            hold('specification and npm examples', a[0] == want if want else a.startswith('ok '), q, a)
        if kind == 'V':
            m = pattern.fullmatch(texts[0])
            if m and not fits(m):
                beyond['versions past 2^64 - 1, which the specification allows and this library refuses'] += 1
                hold('specification, its regular expression', a.endswith('exceeds u64::MAX'), q, a)
            else:
                hold('specification, its regular expression', a.startswith('ok ') == bool(m), q, a)
                if m:
                    hold('text written back', a == 'ok ' + texts[0], q, a)
            if len(texts[0]) <= Version.MAX_LENGTH and not (m and not fits(m)):
                hold('python-semver, versions', a.startswith('ok ') == Version.is_valid(texts[0]), q, a)
        if kind == 'C' and a[0] in '<=>':
            x, y = (Version.parse(t) for t in texts)
            hold('python-semver, precedence', a[0] == {-1: '<', 0: '=', 1: '>'}[x.compare(y)], q, a)
        if kind in 'FPBK' and (a.startswith('ok ') or a in ('yes', 'no')):
            v = Version.parse(texts[0])
            if kind == 'K':
                hold('python-semver, is_compatible', a == ('yes' if v.is_compatible(Version.parse(texts[1])) else 'no'), q, a)
            elif kind == 'F':
                hold('python-semver, finalize_version', a == f'ok {v.finalize_version()}', q, a)
            else:
                part = {'P': 'prerelease', 'B': 'build'}[kind]
                hold('python-semver, replace', a == f'ok {v.replace(**{part: texts[1] or None})}', q, a)
    kinds = Counter('accepted' if a.startswith('ok ') or a in ('yes', 'no') or a[0] in '<=>' else a.split("'")[0] for a in lines[1])
    for who, n in sorted(seen.items()):
        print(f'{who}: {n - wrong[who]} of {n} agree')
    for what, n in beyond.items():
        print(f'{n} {what}')
    print('our answers by kind:', dict(kinds.most_common()))
    # The total is the crate's, which answers every question; the other judges' questions are among those.
    crate_seen, crate_wrong = (sum(n for who, n in c.items() if who.startswith('Rust crate')) for c in (seen, wrong))
    commit = os.environ.get('PORT_COMMIT')
    result.write_text(json.dumps({
        'suite': SUITE, 'passed': crate_seen - crate_wrong, 'total': crate_seen,
        'date': datetime.datetime.now(datetime.UTC).date().isoformat(),
        **({'port_commit': commit} if commit else {}),
        'sections': {who: {'passed': n - wrong[who], 'total': n} for who, n in sorted(seen.items())}}, indent=1) + '\n')
    return 1 if wrong else 0


if __name__ == '__main__':
    verb, *paths = sys.argv[1:]
    paths = [Path(p) for p in paths]
    sys.exit({'questions': write, 'judge': judge}[verb](*paths))
