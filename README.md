# Blood Language Lab

What mistakes can [Blood](https://github.com/anomalyco/blood) catch before a program runs? This independent RMax.ai lab pairs ten small experiments with a working log analyzer. Each experiment has a prediction that a fresh compiler run can contradict.

[Capability matrix](MATRIX.md) · [Experiment sources](experiments/) · [Log analyzer](applications/log-analyzer/src/app.blood)

## Reproduce the results

Use a recent [mise](https://mise.jdx.dev/), Git and a native linker. The recorded run used Apple Silicon with Xcode Command Line Tools. A Linux x86-64 profile pins Clang 20.1.8 and awaits verification. Blood is pre-alpha. The baseline uses 0.0.24 throughout.

```sh
git clone https://github.com/rmax-ai/blood-lang-lab.git
cd blood-lang-lab
# Review mise.toml and the corresponding toolchains profile before trusting them.
mise trust
mise trust toolchains/macos-arm64/mise.toml  # use linux-x86_64 on Linux
./lab install
./lab doctor
./lab verify
```

The launcher selects the host profile with mise and runs Moon 2.6.9. Python 3.13.5 orchestrates the compiler using only the standard library. No agent or account is required to run the lab.

| Command | What it checks |
| --- | --- |
| `./lab quickcheck` | Tool versions, Python contracts and Blood application tests |
| `./lab check` | Also checks and lints the app and runs all ten probes |
| `./lab verify` | Also builds the executable and runs binary fixtures |
| `./lab report` | Repeats verification and replaces MATRIX.md after success |

## Try the analyzer

```sh
printf 'INFO ready\nWARN slow\nDEBUG detail\nERROR timeout\n' | .build/log-analyzer
# info=1 warn=1 error=1 unknown=1
```

The CLI reads up to 16 MiB of UTF-8 from stdin. It counts the first whitespace-separated token of each nonblank line, case sensitively. An unfamiliar token counts as unknown. Exit 1 indicates an I/O failure or excess input. Exit 2 indicates invalid UTF-8. Both errors suppress the summary.

One fixture starts a line with an em space and separates INFO from its message with a nonbreaking space. An early implementation missed it. Blood's split_whitespace handles ASCII whitespace, so the analyzer walks Unicode scalars with is_whitespace instead.

## Read the evidence

Each probe runs in its own temporary package with a fresh Blood store. Moon caching is disabled. [The runner](scripts/lab.py) checks predictions against compiler output and stops on a mismatch. A rejection must identify the expected diagnostic and source file. Probe 10 also checks the exact line and column. Accepted programs must pass check, lint and an executed test.

Try changing the moved-vector example to read the length before moving it. Verification should flag the missing rejection. When upgrading Blood, investigate changes before editing the predictions.

The matrix describes these examples on the recorded toolchain. The zero-allocation probe covers one borrowed sum. The parallel probe checks ordering on five values. Neither establishes throughput or general performance. Private visibility is tested across namespaces inside one package.
