# cinch-semver

Semantic versions in Cinch: read one, compare two, write one back, and ask whether a version
satisfies a requirement such as `>=1.2.3, <1.8`. It ports the Rust crate `semver` 1.0.28
(dtolnay/semver at 7625c7aa3, MIT OR Apache-2.0), the one Cargo uses, with the crate's tests and
its error messages. It is one of the Cinch Ports.

**An independent port, owned by Pehr Anderson, in deference to the upstream authors.** It is not
affiliated with or endorsed by David Tolnay, the Semantic Versioning project or the Cinch project.
Where this library disagrees with the specification on a version, or with the crate on a
requirement, the bug is ours.

## Status

As of 2026-12-25 the library compiles with the pinned Cinch and its 18 tests by hand pass. **Its answers
to 200,051 questions agree with every judge that can speak to them** (Conformance, below). Version requirements
have only the crate as judge, which is also what this port follows. Its claims
are proved (below), for the compiler and options proofs/result.json names. The functions for Rust and
Python are built as a crate and a wheel and installed offline: 45 cases give the same right answers from both,
with no memory leaked (conformance/routes/result.json), on x86-64 Linux only. Each function has a case of about a
million bytes that succeeds, its answer checked with the Rust crate. Neither package is published.

## Scope

| Part | Whose rules | State |
| --- | --- | --- |
| Reading a version | Semantic Versioning 2.0.0. Each of the three numbers must fit an unsigned 64-bit integer, as in the crate; the specification sets no limit. Numbers inside a pre-release may be of any length | Tested |
| Precedence of two versions | Semantic Versioning 2.0.0, item 11 | Tested |
| A total order, build metadata included | The Rust crate's. The specification gives build metadata no place in precedence | Tested |
| Writing a version back | The specification's one spelling | Tested |
| Requirements: `=`, `>`, `>=`, `<`, `<=`, `~`, `^`, `*`, up to 32 joined by commas | **Cargo's, as the Rust crate reads them.** The specification defines no requirement syntax, and Cargo's rules are not npm's nor Python's | Tested |
| Equality of versions, requirements, comparators and operators | The Rust crate's: `>=1` and `>=1.0` differ, though they match the same versions | Tested |
| A digest of each, for use as a key in the standard library's hash map | Ours: equal values have equal digests. The numbers are not the Rust crate's | Tested by hand only |
| A version without its pre-release and build, or with another of either; whether one version may stand in for another | python-semver's `finalize_version`, `replace` and `is_compatible` | Tested |
| npm ranges (`1.2 - 1.4`, `a \|\| b`), `v1.2.3`, a missing minor or patch number in a version | None | Left out: neither the specification nor the crate reads them |
| Raising a version (`bump_minor` and the like in python-semver) | None | Left out: the crate has none |

`semver/version` and `semver/req` are what a program imports; `semver/ident` holds the identifiers
after `-` and `+`, `semver/error` the reasons for a refusal, `semver/scan` the byte reads under them.

**From Rust and Python** (`cinch-semver.cinch`): `check_version`, `check_req`, `compare_precedence`, `compare`,
`matches`, `canonical_req`, `explain_version` and `explain_req`, described in [docs/package-readme.md](docs/package-readme.md).
Each takes text and reads it again at every call. A user of the Rust crate or of python-semver will miss a version as
an object: its major, minor and patch numbers and its pre-release cannot be asked for, a version or requirement cannot
be read once and used many times, and none can be built from numbers or raised.

## What is proved, and what is tested

port.json's `proofs` states each claim, and `proofs/result.json` what the prover answered.

- **Proved, by building with Stage 3:** every byte read is in bounds, no input reaches a trap,
  and every loop ends, on any bytes whatever, valid UTF-8 or not.
- **Checked from the source:** the library does no input or output and calls no C function.
- **Tested, not proved:** that it accepts the right texts, orders them correctly and matches as
  Cargo does. That is what the tests and "Conformance" below are for.

The pinned compiler has two known faults through which it can accept a false proof: it can take a reused
name for the outer one, and it can be talked into a loop that never ends. A text search finds neither
pattern in this library's own code (2026-12-25); the standard library's code was not searched. Both are
rows of the ports' shared list of assumptions, which port.json answers.

## Conformance

Semantic Versioning has no official test suite: we looked for one and found none, in the
specification's repository or elsewhere. So `run.py conformance` asks this library about 200,000
questions on generated texts, and npm's and the specification's own examples, and holds each answer against
whichever of these can speak to it:

| Judge | Judges | Licence |
| --- | --- | --- |
| The specification's suggested regular expression and precedence examples | which texts are versions; which of two comes first | CC BY 3.0 |
| node-semver 7.8.6's test fixtures, the strict ones | the same | ISC |
| python-semver 3.2.2, written apart from the crate | the same; and its own `finalize_version`, `replace` and `is_compatible` | BSD-3-Clause |
| The Rust crate 1.0.28 | every answer: requirements, matching, whether two requirements are equal, and each error message word for word | MIT OR Apache-2.0 |

**For requirements the crate is the only judge, and it is also what this port follows.** Agreement there
shows that the port is faithful, not that the crate is right: a mistake of the crate's would be
repeated here unseen. No other project reads Cargo's rules that we know of.
All four are fetched at upstream.json's pins and none is copied here.

Run on 2026-12-25 with no differences (conformance/verdict.txt). 721 of the versions asked have a number past
2^64 - 1, which the specification allows; this library refuses them, as the crate does.

## Speed

**Slower than the Rust crate in all four cases, by 1.8 to 7.1 times, and faster than python-semver in all three it has**
(2026-12-25). `run.py compare` times the three on the same versions and requirements, in one process and on one
clock (compare.cinch). The crate's loops are Rust, one call a case; python-semver is called once for each version,
so its times include that call.

What each checks of its input was read in its source (bench/checks.json). cinch-semver and the Rust crate check the
same things: zeros in front, numbers past 64 bits, the characters allowed, empty identifiers. python-semver differs
both ways: its numbers have no limit of their own, and it refuses a text of more than 255 characters, which the other
two read. Comparing two versions already read checks nothing in any of them.

Reading a version and reading a requirement are each one loop since the run before this one, on the same day and
machine. `parse` went from 0.419 ms to 0.310, and `match/text`, which reads requirements, from 0.731 to 0.614; the
crate's own times moved by about 3% at most.

The library has changed since these figures: a scan no longer makes an object for where it ended. Counted, not timed,
`parse` now runs 5% fewer instructions and `match/text` 19% fewer.

<!-- portbench:begin -->
<!-- DO NOT CHANGE - Autogenerated by portbench render.py. Edit the records in bench/results/ (by a bench run) instead. -->

2026-12-25 on chatg: chatg, 12 cores (Intel(R) Core(TM) Ultra X7 358H, microcode 0x11a), a KVM guest on girdwood, kernel 7.0.0-56-generic, load 0.9, 1.0, 2.3 at the start; Cinch Stage 3 at upstream `dd48b4847` (2026-12-24), unpatched; `--opt 2`, LTO thin. Milliseconds, the median of 10 launches' medians, each over 20 rounds after a warm-up; the chart shows every round and each median's 95% interval. Every implementation gave the same answer. The full report, with every run so far: [bench/report/](bench/report/README.md).

![cinch-semver against semver-rs: from 1.8x slower (match/once) to 7.1x slower (match/text) (time per call, lower is faster): read, order and match semantic versions · semver/compare/2026-12-25T1335-chatg](bench/report/2026-12-25T1335-chatg.svg)

Each round is a faint dot and each median a large one with its 95% interval; the axis is logarithmic.

**read, order and match semantic versions, `semver/compare/2026-12-25T1335-chatg`: time per call in milliseconds, and Cinch's time over each other's.** Cinch is faster than semver-rs in 0 of 4 cases and slower in 4; faster than python-semver in 3 of 3 cases. A time is the median of 10 launches' medians, each over 20 rounds; a ratio is each launch's median of its rounds paired, then the median over launches, and below 1 Cinch is faster.

| case: what it times | cinch-semver, ms per call | semver-rs, ms per call | Cinch / semver-rs, time ratio, below 1 = Cinch faster | python-semver, ms per call | Cinch / python-semver, time ratio, below 1 = Cinch faster |
|---|---|---|---|---|---|
| read 16 versions, 400 times (parse) | 0.310 | 0.0472 | 6.58 | 22.9 | 0.0135 |
| order 16 versions already read, 4,000 times (compare) | 0.165 | 0.0671 | 2.43 | 53.2 | 0.00309 |
| read 12 requirements such as >=1.2.3 and ask each of a version, 400 times (match/text) | 0.614 | 0.0870 | 7.10 | 20.0 | 0.0308 |
| ask one requirement, already read, of 16 versions, 4,000 times (match/once) | 0.422 | 0.239 | 1.77 |  |  |

Every difference is significant at p < 0.05 (Wilcoxon's signed-rank test on the paired ratios, and the 95% interval lies beyond 1 by more than 5%, the spread between separate runs).
<!-- portbench:end -->

## Friction met

What slowed the port, by number in the Cinch Patch Series' friction log
([friction.md](https://github.com/pehr-net/cinch-patch-series/blob/main/friction.md)). Nothing here was new to it.

- **13**: a parameter named by a reserved word is refused without the word being called reserved. One
  such name was found by reading, before the first build.
- **118 and 120**: a name used again inside a `let` or a pattern can silently mean the outer one. The
  library uses no name again, which a text search checks.

## Working here

Cinch, and anything third-party, runs only on a machine set aside for it, through cinch-ports'
driver and a runner ([cinch-ports](https://github.com/pehr-net/cinch-ports), "Runners"):

```bash
python3 ../cinch-ports/run.py --list
```

`fetch` once, then `stage3` for the tests, `conformance`, `prove` for the claims, and `exports` to
call the library from Rust and Python as an installed crate and wheel would.

## Layout

| Path | What it is |
| --- | --- |
| `semver/` | The library |
| `main.cinch`, `tests/` | The crate's own tests, every case but one that pads through Rust's formatter and the hashing one |
| `cinch-semver.cinch`, `conformance/routes/`, `package.toml`, `docs/package-readme.md` | The library as a Python wheel and a Rust crate, the calls that test both, and their page |
| `compare.cinch`, `bench/`, `competitors/`, `routes/crates/` | The comparison with the crate and python-semver, its records, the crate's side of it, and what it links |
| `testee.cinch`, `conformance/` | The questions, the crate's program that answers them, and the judge |
| `proofs/` | The checks behind port.json's claims, and false versions of each, which must be refused |
| `port.json`, `steps/`, `upstream.json`, `upstream-ledger.json` | What ships and runs, and what the port follows |
| `scratch/` | This checkout's leavings, never committed |

## Licence

Apache-2.0 ([LICENSE](LICENSE)). The library is a translated, modified work derived from the Rust
crate, taken under Apache-2.0; [NOTICE](NOTICE) says what is whose.

## Feature coverage

<!-- coverage:begin -->
Counted by function, against the Rust crate semver 1.0.28, and python-semver 3.2.2 where it has more: 49 public functions, of which 37 are planned here.

| | of all functions | of the planned ones |
|---|---|---|
| Code | 69% (34 of 49) | 91% (34 of 37) |
| Tests | 42% (21 of 49) | 56% (21 of 37) |
| Proved in bounds | 0% (0 of 49) | 0% (0 of 37) |
| Proved never to trap | 0% (0 of 49) | 0% (0 of 37) |
| Proved to end | 0% (0 of 49) | 0% (0 of 37) |
| Proved right | 0% (0 of 49) | 0% (0 of 37) |

Code: we have it, for a program in Cinch; what Rust and Python can call is said elsewhere on this page. Tests: its answers were compared with the reference or an official test set. The three proofs of safety are counted apart: in bounds (every read and write by index stays inside its buffer), never to trap (running out of memory or stack is not counted as one), and always to end. All three hold of 0% (0 of 49), which is the one figure the results page gives. Proved right: that it gives the right answer is proved. A proof is of the port's own code: what that calls in the standard library is outside it, unless the claim says otherwise. A function with no read by index, or nothing that can trap, is ticked only where a claim covers it, and a type or a constant has nothing to prove and is not. Computed from the committed list and results, never typed in.

**Not written yet:** `Version: Serialize and Deserialize`, `VersionReq: Serialize and Deserialize`, `Comparator: Serialize and Deserialize`.

**Left out on purpose:**

- `Debug text of every type`: text for Rust's own debugging, and the same facts as Display
- `python-semver: bump_major`, `python-semver: bump_minor`, `python-semver: bump_patch`, `python-semver: bump_prerelease`, `python-semver: bump_build`, `python-semver: next_version`: raises a version, which the Rust crate doesn't do
- `python-semver: match`: one comparison by precedence, which compare-precedence answers; requirements here are Cargo's
- `python-semver: to_tuple, to_dict, indexing and iteration`: the version's fields, in Python's own containers
- `python-semver: parse with minor and patch optional`: neither the specification nor the crate reads a version without all three numbers
- `python-semver: max_ver, min_ver and the other functions outside its class`: deprecated there, each for a method of the class or for max, min and str
- `python-semver: its command, pysemver`: a program, not a function
<!-- coverage:end -->
