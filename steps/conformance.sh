# Ask this library, built by Stage 3, and the Rust crate the same questions, and judge the answers
# (conformance/judge.py); the verdict is printed, and brought back with
# its counts (port.json, step "conformance").
# Argument: the optimisation level (2).
set -eo pipefail
at="$PORT_CACHE/conformance"; mkdir -p "$at"
CINCH_SHARED_CACHE="$CINCH_STAGE3_CACHE" "$CINCH_PROJECT" --stage "$CINCH_STAGE3" --root . \
  --out "$PORT_CACHE/programs" --opt "${1:-2}" testee.cinch 2>&1 | tail -3
CARGO_TARGET_DIR="$at/target" cargo build --release --locked --offline --quiet --manifest-path conformance/reference/Cargo.toml
export PYTHONPATH="$PORT_SRC/python-semver/src" PYTHONDONTWRITEBYTECODE=1
python3 conformance/judge.py questions "$PORT_SRC" "$at/questions.txt"
"$PORT_CACHE/programs/testee" "$at/questions.txt" > "$at/ours.txt"
"$at/target/release/reference" "$at/questions.txt" > "$at/crate.txt"
python3 conformance/judge.py judge "$PORT_SRC" "$at/questions.txt" "$at/ours.txt" "$at/crate.txt" "$PORT_OUT/result.json" | tee "$PORT_OUT/verdict.txt"
