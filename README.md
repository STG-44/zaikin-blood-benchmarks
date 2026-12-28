# ZAIKIN Blood Benchmarks

Reproducible, correctness-checked comparisons between Blood and Rust, covering runtime, memory and build performance.

**Status: planning / pre-alpha.** Implementation and performance are not yet verified; this repository establishes the design and initial backlog. This is an independent community project, not an official Blood project.

## Planned scope

- Matched workloads, input data, numeric precision and observable output checks.
- Record compiler versions, flags, OS, hardware, wall-clock time, CPU time and peak RSS.
- Report raw samples, medians and dispersion rather than selecting only best runs.

## Roadmap

- [ ] Define a machine-readable results format and reproducibility protocol.
- [ ] Implement matched vector arithmetic and array-processing workloads in both languages.
- [ ] Add ECS-like iteration, allocation, parsing and serialization workloads.
- [ ] Publish repeatable reports with raw results and known limitations.

## First milestone: Define benchmark protocol and implement the first paired workload

- [ ] Pin both toolchain versions and document optimization flags.
- [ ] Use the same deterministic input and checksum in both implementations; verify equality before timing.
- [ ] Record at least 10 measured samples per variant, warm-up policy, hardware and OS metadata.
- [ ] Publish raw readings and summary; separate compilation time from execution time.

## Boundaries

Do not claim that one language is universally faster; no mixed workloads or unverifiable results.

## Ecosystem

Planned dependencies or comparison partners: [ZAIKIN Blood Math](https://github.com/STG-44/zaikin-blood-math).

Other projects: [ZAIKIN Blood Math](https://github.com/STG-44/zaikin-blood-math) · [ZAIKIN Blood ECS](https://github.com/STG-44/zaikin-blood-ecs) · [ZAIKIN Blood Vulkan](https://github.com/STG-44/zaikin-blood-vulkan) · [ZAIKIN Blood Assets](https://github.com/STG-44/zaikin-blood-assets) · [ZAIKIN Blood Physics](https://github.com/STG-44/zaikin-blood-physics) · [ZAIKIN Blood Engine](https://github.com/STG-44/zaikin-blood-engine).

## Development and contributing

- English documentation and issue discussions are preferred for international contributors.
- Linux x86-64 is the first target; other platforms are goals, not confirmed support.
- Pin and document the actual Blood toolchain before introducing code. Keep source, tests, examples and benchmark results reproducible.
- Every change should include tests or a clear validation plan. Report compiler bugs with minimal reproductions and version information; do not publish secrets or third-party code without permission.
- Prefer simple, measurable implementations and small reviewed commits. Track experimental API changes explicitly.

## License

MIT — see [LICENSE](LICENSE).
