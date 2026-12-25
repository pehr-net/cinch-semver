# cinch-semver

Semantic versions, and Cargo's version requirements, read by a library written in Cinch. Linux,
64-bit.

```python
import cinch_semver

cinch_semver.compare_precedence("1.0.0-beta.2", "1.0.0-beta.11")   # -1
cinch_semver.matches(">=1.2.3, <1.8", "1.7.0")                     # 1
cinch_semver.explain_version("1.2")   # b"unexpected end of input while parsing minor version number"
```

| Function | Gives |
| --- | --- |
| `check_version(text)`, `check_req(text)` | 0 when the text reads, else a code from 1 to 12 |
| `compare_precedence(a, b)` | -1, 0 or 1 by Semantic Versioning 2.0.0; 2 when either is not a version |
| `compare(a, b)` | the same with build metadata counted, in the Rust crate `semver`'s order |
| `matches(requirement, version)` | 1 or 0; a code, negated, when either does not read |
| `canonical_req(text)` | the requirement in its one spelling; an error with a code when it does not read |
| `explain_version(text)`, `explain_req(text)` | why a text does not read, empty when it does |

Requirements follow Cargo's rules, not npm's or Python's. The Rust crate has the same functions and
returns the same answers. The codes are listed at the top of `cinch-semver.cinch`.

An independent port of the Rust crate `semver` by David Tolnay, not affiliated with or endorsed by
its author or the Semantic Versioning project. Apache-2.0.
