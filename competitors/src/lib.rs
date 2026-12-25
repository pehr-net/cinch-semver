//! The semver crate's side of compare.cinch. The loops are here and not in Cinch, so the crate pays
//! for no call through the route but one per timed case.
pub mod clocks;

use semver::{Version, VersionReq};
use std::hint::black_box;

/// The rounds a launch makes: `PORTBENCH_ROUNDS`, else `default`.
pub fn rounds(default: i64) -> i64 {
    clocks::portbench_rounds(default)
}

/// One case's texts and, for the cases that start from them, what they read as.
pub struct Work {
    versions: Vec<String>,
    read: Vec<Version>,
    requirements: Vec<String>,
}

/// The versions and the requirements, one a line each.
pub fn work(versions: &str, requirements: &str) -> Work {
    let versions: Vec<String> = versions.lines().map(String::from).collect();
    Work {
        read: versions.iter().map(|t| Version::parse(t).unwrap()).collect(),
        requirements: requirements.lines().map(String::from).collect(),
        versions,
    }
}

fn count(passes: i64, mut pass: impl FnMut() -> usize) -> i64 {
    (0..passes).map(|_| pass() as i64).sum()
}

/// How many of the versions read, over `passes` passes.
pub fn parse(w: &Work, passes: i64) -> i64 {
    count(passes, || w.versions.iter().filter(|t| black_box(Version::parse(black_box(t))).is_ok()).count())
}

/// How many versions come before the next in the list.
pub fn compare(w: &Work, passes: i64) -> i64 {
    count(passes, || w.read.windows(2).filter(|p| black_box(&p[0]) < black_box(&p[1])).count())
}

/// How many versions satisfy the requirement beside them, each requirement read first.
pub fn read_and_match(w: &Work, passes: i64) -> i64 {
    count(passes, || {
        w.requirements.iter().zip(&w.read).filter(|(r, v)| VersionReq::parse(black_box(r)).is_ok_and(|r| r.matches(black_box(v)))).count()
    })
}

/// How many versions satisfy one requirement, read once.
pub fn select(w: &Work, requirement: &str, passes: i64) -> i64 {
    let r = VersionReq::parse(requirement).unwrap();
    count(passes, || w.read.iter().filter(|v| black_box(&r).matches(black_box(v))).count())
}
