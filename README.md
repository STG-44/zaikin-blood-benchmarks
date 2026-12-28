# ZAIKIN Blood Benchmarks

## When does a wider cross product help?

A mesh loader may mistake a thin triangle for a degenerate one if the two products in a determinant round
to the same number. This experiment measures time on ordinary inputs and tests accuracy on **separate** adversarial inputs.
The two wide implementations use the same precision policy. The upstream package is a speed and accuracy baseline with different semantics.

| Implementation | Median for 8,388,608 crosses | MAD | Exact +1 on thin cases |
| --- | ---: | ---: | ---: |
| [Blood math 0.0.25](blood/baseline.blood), f32 arithmetic | 14.870 ms | 0.019 ms | 0 / 1,024 |
| [Blood with zmath](blood/wide.blood), f64 intermediates | 25.191 ms | 0.029 ms | 1,024 / 1,024 |
| [Rust](rust/cross.rs), f64 intermediates | 27.834 ms | 0.008 ms | 1,024 / 1,024 |

[Raw samples and metadata](results/cross-linux-52284383064.json) · [Workflow log](https://github.com/STG-44/zaikin-blood-benchmarks/actions/runs/52284383064) · [Tested source](https://github.com/STG-44/zaikin-blood-benchmarks/tree/3315fbb92ead8049706f6e052bd241836d2bec17)

These results come from a single shared GitHub Actions runner, Intel Xeon 6975P-C, Ubuntu 24.04.5 x86-64.
They describe one kernel. Changes in machine, toolchain, cache state and workload can change the ranking.
The baseline took less time on the ordinary workload. Wider intermediates cost about 69% more time in Blood
and retained the expected determinant on this specific stress set. Code that needs the sign when products nearly
cancel may benefit from paying that cost selectively, for example while importing a mesh.

## Reproduce on Linux x86-64

Use a CPU with x86-64-v3 support, Python 3.10+, GNU time at `/usr/bin/time`, Git, rustup, Clang 16+ and
[Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25). Run from the checkout root.

```sh
rustup toolchain install 1.91.1 --profile minimal
(cd blood && blood pkg fetch && blood check)
python3 run.py
```

The [workflow](.github/workflows/cross.yml) shows the verified compiler archive and checksum.
[package.lock](blood/package.lock) records the two package revisions. The original run generated that lock with
`blood pkg lock`. The committed lock lets subsequent runs fetch those exact sources.
The driver builds three executables and writes `out/cross.json`. Pin the CPU or reduce host contention when
comparing revisions locally. No elevated privileges are required for the measurements.

## What is measured

1. Each binary constructs 32,768 deterministic three-component vectors. Coordinates are small integer values
   stored as `f32`. Allocation and construction are outside the kernel timer.
2. For offsets 1 through 256, each vector is crossed with the vector that many slots ahead, wrapping around.
   All three components contribute to a running `f64` checksum, weighted 1, 3 and 7. The timer includes indexing,
   cross products and the checksum. Each variant must match an independent Python integer calculation
   (sum −4,160,218, binary64 bits `13929560448329318400`).
3. Two untimed warm-up runs per variant check the output before measurements. Each of the six possible orders
   runs twice, giving 12 measured processes per variant. The table reports median and median absolute deviation
   (MAD) of internal elapsed time. No samples are dropped.
4. After timing, the accuracy check uses the two edges `(n+1,n,0)` and `(n+2,n+1,0)` for n from 8192 to 9215.
   The exact Z component is `(n+1)^2 − n(n+2) = 1`. A hit requires exactly +1. This deliberately difficult family
   does not estimate the frequency of rounding errors in real meshes. See the [upstream example](https://github.com/anomalyco/blood/issues/10051).

## Reproduction details

Blood runs with `--release` and `BLOOD_CPU=x86-64-v3`. Rust uses `-C opt-level=3 -C overflow-checks=yes -C target-cpu=x86-64-v3`.
The receipt records the full compiler commands, versions and build timings. The build cache is shared
between the two Blood programs, so build timings are diagnostics only. The Rust code is a small scalar reference.

In schema 1, `samples` are in execution order. `kernel_ns` excludes setup. Whole-process `wall_ns` includes
the GNU time wrapper. `user_s`, `system_s` and `max_rss_kib` come from GNU time, with coarse CPU time resolution.
`winding_hits` counts exact +1 outputs. `checksum_bits` is a decimal string to avoid losing precision in JSON readers.

## Next experiments

- Add a mesh corpus with documented provenance and a separate higher-precision reference.
- Measure complete mesh import, including vertex fetch and normal generation, separately from arithmetic.
- Record further machines and software versions with the same inputs before making recommendations.

Related library: [ZAIKIN Blood Math](https://github.com/STG-44/zaikin-blood-math/pull/2). New benchmark contributions
should include reproducible commands, a correctness reference, raw samples and limitations.

## License

MIT — see [LICENSE](LICENSE).
