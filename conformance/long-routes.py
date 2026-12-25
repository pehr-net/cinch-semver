#!/usr/bin/env python3
"""Write the long route inputs in conformance/routes, a million bytes of the smallest identifiers, and check their answers.

    python3 conformance/long-routes.py                  write them
    python3 conformance/long-routes.py --ask REFERENCE  ask the Rust crate about those here; REFERENCE is
                                                        the program conformance/reference builds

long-a.bin and long-b.bin are 1.0.0 with a pre-release of 500,000 one-letter identifiers, alike but
for the last. That each is a version is checked with the regular expression semver.org publishes, and
their order by its rule: identifiers compare from the left, letters in ASCII order, numbers as numbers.
long-1.bin and long-2.bin have one identifier, a number of a million digits, alike but for the last.
long-req.bin is a requirement of 32 comparators, the most there may be, each with a pre-release of 15,600
one-letter identifiers; long-above.bin asks for a version above long-a's; long-spaces.bin has a million
spaces after its operator. The answers about requirements are the crate's, by --ask.
"""
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent / 'routes'
PUBLISHED = re.compile(
    r'^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)'
    r'(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?'
    r'(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$')

REQS = {
    'req': ', '.join(f'{i}.0.0-' + 'a.' * 15_599 + 'a' for i in range(32)),
    'above': '>1.0.0-' + 'a.' * 499_999 + 'a',
    'spaces': '>=' + ' ' * 1_000_000 + '1.0.0-a',
}


def ask(reference):
    """The crate's answer to each question the long cases put, as cases.json states it."""
    a, b, one, two, req, above, spaces = ((HERE / f'long-{n}.bin').read_text() for n in ('a', 'b', '1', '2', 'req', 'above', 'spaces'))
    spelled = ', '.join('^' + c for c in REQS['req'].split(', '))
    asked = [
        (('V', a), 'ok ' + a), (('C', a, b), '< <'), (('C', b, a), '> >'), (('C', one, two), '< <'),
        (('R', req), 'ok ' + spelled), (('R', spaces), 'ok >=1.0.0-a'),
        (('M', '>=1.0.0-a', b), 'yes'), (('M', above, b), 'yes'), (('M', above, a), 'no'),
    ]
    with tempfile.NamedTemporaryFile('w', suffix='.txt') as f:
        f.write(''.join('\t'.join(q) + '\n' for q, _ in asked))
        f.flush()
        said = subprocess.run([reference, f.name], capture_output=True, text=True, check=True).stdout.splitlines()
    assert len(said) == len(asked)
    wrong = [i for i, ((_, want), got) in enumerate(zip(asked, said)) if want != got]
    print(f'the crate answers {len(asked) - len(wrong)} of {len(asked)} long questions as stated', *wrong)
    return 1 if wrong else 0


if sys.argv[1:2] == ['--ask']:
    sys.exit(ask(sys.argv[2]))

for name, text in REQS.items():
    (HERE / f'long-{name}.bin').write_text(text)
read = {}
for last in 'ab':
    text = '1.0.0-' + 'a.' * 499_999 + last
    read[last] = PUBLISHED.match(text)[4].split('.')
    assert len(read[last]) == 500_000
    (HERE / f'long-{last}.bin').write_bytes(text.encode())
assert read['a'] < read['b']
number = {}
for last in '12':
    text = '1.0.0-' + '9' * 999_999 + last
    number[last] = PUBLISHED.match(text)[4]
    assert number[last].isdigit() and len(number[last]) == 1_000_000
    (HERE / f'long-{last}.bin').write_bytes(text.encode())
assert number['1'] < number['2']  # of one length, so in the digits' order
print('long-1.bin and long-2.bin: versions, the first before the second')
print('long-a.bin and long-b.bin: versions, the first before the second')
