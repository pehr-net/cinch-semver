//! Answers conformance/corpus.py's questions with the `semver` crate: a file of questions in, a
//! line of answer each out, in the words testee.cinch uses.

use semver::{BuildMetadata, Prerelease, Version, VersionReq};
use std::cmp::Ordering;
use std::io::Write;

fn sign(o: Ordering) -> &'static str {
    match o {
        Ordering::Less => "<",
        Ordering::Equal => "=",
        Ordering::Greater => ">",
    }
}

fn answer(line: &str) -> Result<String, semver::Error> {
    let mut parts = line.split('\t');
    let kind = parts.next().unwrap_or("");
    let a = parts.next().unwrap_or("");
    let b = parts.next().unwrap_or("");
    Ok(match kind {
        "V" => format!("ok {}", Version::parse(a)?),
        "R" => format!("ok {}", VersionReq::parse(a)?),
        "C" => {
            let (x, y) = (Version::parse(a)?, Version::parse(b)?);
            format!("{} {}", sign(x.cmp_precedence(&y)), sign(x.cmp(&y)))
        }
        "M" => {
            let (r, v) = (VersionReq::parse(a)?, Version::parse(b)?);
            if r.matches(&v) { "yes" } else { "no" }.to_string()
        }
        "E" => if VersionReq::parse(a)? == VersionReq::parse(b)? { "yes" } else { "no" }.to_string(),
        "F" => {
            let v = Version::parse(a)?;
            format!("ok {}", Version::new(v.major, v.minor, v.patch))
        }
        "P" => {
            let v = Version::parse(a)?;
            format!("ok {}", Version { pre: Prerelease::new(b)?, ..v })
        }
        "B" => {
            let v = Version::parse(a)?;
            format!("ok {}", Version { build: BuildMetadata::new(b)?, ..v })
        }
        "K" => "not in the crate".to_string(),
        _ => "unknown question".to_string(),
    })
}

fn main() {
    let path = std::env::args().nth(1).expect("the corpus file");
    let text = std::fs::read_to_string(path).expect("a readable corpus");
    let mut out = String::new();
    for line in text.split_terminator('\n') {
        out.push_str(&answer(line).unwrap_or_else(|e| e.to_string()));
        out.push('\n');
    }
    std::io::stdout().write_all(out.as_bytes()).unwrap();
}
