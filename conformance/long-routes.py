#!/usr/bin/env python3
"""Write the long route inputs in conformance/routes, a million bytes of the smallest identifiers, and check their answers.

    python3 conformance/long-routes.py

long-a.bin and long-b.bin are 1.0.0 with a pre-release of 500,000 one-letter identifiers, alike but
for the last. That each is a version is checked with the regular expression semver.org publishes, and
their order by its rule: identifiers compare from the left, letters in ASCII order, numbers as numbers.
long-1.bin and long-2.bin have one identifier, a number of a million digits, alike but for the last.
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
number = {}
for last in '12':
    text = '1.0.0-' + '9' * 999_999 + last
    number[last] = PUBLISHED.match(text)[4]
    assert number[last].isdigit() and len(number[last]) == 1_000_000
    (HERE / f'long-{last}.bin').write_bytes(text.encode())
assert number['1'] < number['2']  # of one length, so in the digits' order
print('long-1.bin and long-2.bin: versions, the first before the second')
print('long-a.bin and long-b.bin: versions, the first before the second')
