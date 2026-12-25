"""The questions this library, the Rust crate and python-semver are all asked: one a line, a
letter and one or two texts between tabs, the same for the same seed.

    V text         is it a version, and how is it written back
    R text         is it a requirement, and how is it written back
    C a <tab> b    the order of two versions, by precedence and in full
    M req <tab> v  does the version satisfy the requirement
    E a <tab> b    are two requirements equal
    F v            the version without its pre-release and build
    P v <tab> pre  the version with another pre-release; B the same for its build
    K a <tab> b    may what was written for one version use the other, by python-semver's rule

Most texts are valid or one small edit from it, since random bytes stop at the first character.
"""
import random
import re

NUMBERS = ['0', '1', '2', '3', '9', '10', '11', '99', '01', '00', '18446744073709551615', '18446744073709551616',
           '18446744073709551609', '18446744073709551620', '99999999999999999999', '9223372036854775807', '9223372036854775808']
IDENTS = ['alpha', 'beta', 'rc', 'x', 'X', 'a', 'A', 'z', '-', '--', '0', '1', '2', '10', '11', '01', '001', '0a', '1a', '00a', 'alpha-1',
          '18446744073709551616', '123456789012345678901234567890', '-1', '']
JUNK = [' ', '.', '-', '+', '*', 'x', ',', '=', '>', '<', '~', '^', '0', '7', 'v', '|', "'", '\\', '"', '\x00', '\x07', '\x1f', '\x7f',
        '\r', '\u0085', '\u00e9', '\u20ac', '\U0001f600', '_', '/', ':', '@', '[', '`', '{']
OPS = ['', '', '=', '>', '>=', '<', '<=', '~', '^']


def number(r):
    return r.choice(NUMBERS[:6]) if r.random() < 0.93 else r.choice(NUMBERS)


def idents(r):
    return '.'.join(r.choice(IDENTS[:-1]) if r.random() < 0.98 else '' for _ in range(r.randint(1, 4)))


def version(r):
    s = f'{number(r)}.{number(r)}.{number(r)}'
    if r.random() < 0.45:
        s += '-' + idents(r)
    if r.random() < 0.25:
        s += '+' + idents(r)
    return s


def comparator(r):
    parts = [number(r)]
    for _ in range(r.randint(0, 2)):
        parts.append(r.choice('*xX') if r.random() < 0.12 else number(r))
    s = r.choice(OPS) + ' ' * (r.random() < 0.2) + '.'.join(parts)
    if len(parts) == 3 and r.random() < 0.35:
        s += '-' + idents(r)
    if len(parts) == 3 and r.random() < 0.1:
        s += '+' + idents(r)
    return s


def requirement(r):
    if r.random() < 0.03:
        return r.choice(['*', 'x', 'X', ' * ', '*,1', '*.1', '', ' '])
    count = r.choice([1, 1, 1, 2, 2, 3]) if r.random() < 0.98 else r.randint(31, 34)
    return r.choice([',', ', ', ' , ']).join(comparator(r) for _ in range(count))


def edited(r, s):
    """`s` with one character put in, taken out or changed."""
    at, c = r.randint(0, len(s)), r.choice(JUNK)
    return r.choice([s[:at] + c + s[at:], s[:at] + s[at + 1:], s[:at] + c + s[at + 1:]])


def near(r, s):
    """A version close to `s`: a number moved by one, or its suffixes changed."""
    m = re.match(r'(\d+)\.(\d+)\.(\d+)', s)
    if not m:
        return version(r)
    parts = [int(x) for x in m.groups()]
    parts[r.randrange(3)] += r.choice([-1, 0, 0, 1])
    s = '.'.join(str(max(0, p)) for p in parts)
    return s + ('-' + idents(r) if r.random() < 0.5 else '') + ('+' + idents(r) if r.random() < 0.2 else '')


def questions(seed, count):
    r = random.Random(seed)
    for _ in range(count):
        v = version(r)
        yield 'V', v
        yield 'V', edited(r, v)
        yield 'C', v, near(r, v)
        yield 'C', v, version(r)
        q = requirement(r)
        yield 'R', q
        yield 'R', edited(r, q)
        yield 'M', q, version(r)
        named = re.search(r'\d+(\.\d+){0,2}', q)
        base = '.'.join((named[0].split('.') + ['0', '0'])[:3]) if named else version(r)
        yield 'M', q, near(r, base)
        yield 'M', q, base + (q[named.end():].split(',')[0].strip() if named and q[named.end():][:1] == '-' else '')


def respelled(r, q):
    """The requirement `q` written another way: mostly equal, by the crate's rule."""
    parts = [p.strip() for p in q.split(',')]
    if r.random() < 0.15:
        r.shuffle(parts)
    if r.random() < 0.3:
        parts = [p if p[:1] in '=<>~^*xX' else '^' + p for p in parts]
    if r.random() < 0.3:
        parts = [re.sub(r'(?<=\.)[*xX](?=\.|$)', r.choice('*xX'), p) for p in parts]
    return r.choice([',', ', ', ' , ']).join(re.sub(r'^([=<>~^]+) *', lambda m: m[1] + ' ' * r.randint(0, 2), p) for p in parts)


def more(seed, count):
    """The questions about equality and about changing a version."""
    r = random.Random(seed)
    for _ in range(count):
        q = requirement(r)
        yield 'E', q, respelled(r, q)
        yield 'E', q, edited(r, respelled(r, q))
        v = version(r)
        yield 'F', v
        yield 'P', v, idents(r) if r.random() < 0.9 else r.choice(['', edited(r, idents(r))])
        yield 'B', v, idents(r) if r.random() < 0.9 else r.choice(['', edited(r, idents(r))])
        yield 'K', v, near(r, v)
        yield 'K', v, v.split('+')[0] if r.random() < 0.5 else re.sub(r'\.\d+(?=[-+]|$)', '.9', v, count=1)
