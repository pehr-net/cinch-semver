#!/usr/bin/env python3
"""Write the long route inputs in conformance/routes, a million bytes of the smallest identifiers, and check their answers.

    python3 conformance/long-routes.py

long-a.bin and long-b.bin are 1.0.0 with a pre-release of 500,000 one-letter identifiers, alike but
for the last. That each is a version is checked with the regular expression semver.org publishes, and
their order by its rule: identifiers compare from the left, letters in ASCII order.
"""
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent / 'routes'
PUBLISHED = re.compile(
    r'^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)'
    r'(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?'
    r'(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$')

read = {}
for last in 'ab':
    text = '1.0.0-' + 'a.' * 499_999 + last
    read[last] = PUBLISHED.match(text)[4].split('.')
    assert len(read[last]) == 500_000
    (HERE / f'long-{last}.bin').write_bytes(text.encode())
assert read['a'] < read['b']
print('long-a.bin and long-b.bin: versions, the first before the second')
