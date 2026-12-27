# Blood Language Lab

What mistakes can [Blood](https://github.com/anomalyco/blood) catch before a program runs? This independent RMax.ai lab pairs thirty small experiments with a working log analyzer. Each experiment has a prediction that a fresh compiler run can contradict.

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
| `./lab check` | Also checks and lints the app and runs all thirty probes |
| `./lab verify` | Also builds the executable and runs binary fixtures, KV, registry, CI and evaluation tests |
| `./lab report` | Repeats verification and replaces MATRIX.md and findings.json after success |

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

## Persistent key-value experiment

After `./lab kv`, try separate processes against a new journal in a trusted directory.

```sh
dir=$(mktemp -d)
.build/kv "$dir/log" put status "ready now"
.build/kv "$dir/log" get status  # ready now
.build/kv "$dir/log" delete status
.build/kv "$dir/log" get status  # exits 3
```

Every invocation scans the whole journal and retains the latest value for the requested key. Put appends `P<TAB>key<TAB>value<LF>` and delete appends `D<TAB>key<LF>`. Deleting a missing key succeeds. Keys and values are nonempty UTF-8, up to 128 and 4096 bytes respectively, without tabs, CR, LF or NUL. The journal limit is 1 MiB.

| Exit | Meaning |
| --- | --- |
| 0 | Success |
| 1 | I/O failure or journal limit |
| 2 | Invalid arguments |
| 3 | Missing key on read |
| 4 | Malformed UTF-8, record or truncated tail |

Use a single writer with exclusive access. An invalid log blocks updates. The program does not repair it. A failed append can leave a partial tail. There is no locking, compaction, checksum or power-loss durability guarantee. The tests cover recovery across process restarts and refusal of malformed logs.

## Reusing the evidence

`./lab report` writes [findings.json](findings.json) and the matrix from the same observations. See [schema version 1](findings.schema.json). A mismatch stops the run before publication. Regenerate twice on the same host and compare both outputs byte for byte before accepting an updated baseline.

`./lab findings` checks registry and probe contracts. `./lab eval` runs the [offline evaluation pilot tests](agent-evals/README.md). Synthetic traces exercise scoring only. No live model comparisons have been made.

The Linux workflow uses a read-only token and runs only the quick check. Offline checks of its configuration run with `./lab ci-contract`. Linux execution is pending.
