# Validation matrix — what has actually been run, on what, with what evidence

**Status:** audit. ROADMAP milestone 0.10 requires *"every advertised command
hardware-validated"*. **That is not true today, and this document is the list of why
not.** It exists to be uncomfortable: every row that says UNVALIDATED is a claim
quantfit currently makes on the strength of unit tests and prose alone.

**Method.** Every row below is transcribed from an artifact in this repository —
`CHANGELOG.md`, a `docs/` protocol file, a workflow in `.github/`, or a test file —
and cites it. Nothing is included because it "obviously works". Where a run is
*implied* by a bug fix rather than *recorded* with numbers, the row says so and does
not count as validation.

### Selected-axis reference action (0.57.0; source checks from 2026-11-07)

| Surface | Software evidence | Boundary |
| --- | --- | --- |
| `axis-thresholds` | `tests/test_action_axis.py` executes the action's input, preflight, argv, reader and exit scripts against native saved reports. | Synthetic canonical counts. Quoted entries, LF/CRLF, mode conflicts, native 0/2/3/4/5 and original source preservation; no inference or human truth. |
| `axis-results-json` / summary | Tests compare fixed per-axis output to the native artifact and assert per-axis JUnit, zero-risk handling, diagnostic flags and typed/private-field refusals. | Native math and verdicts remain authoritative. Per-axis resolution is conditional, with no combined MDE or joint-error claim. |
| Empty `artifact-name` | Action structure tests assert the existing uploader's opt-out and default. | No new uploader or private content. Actual platform execution is qualified by hosted CI. |
| Installed consumer | `tools/ci_action_axis.py`; five additional local-action calls inside the existing nine `consumer-action` jobs. | Candidate wheel, saved counts, unchanged input SHA and actual code/output/JUnit assertions. Hosted and public release evidence are recorded separately. |

Reproduce local source checks as recorded in
`validation/2026-11-07-action-axis/README.md`. Platform execution and installed
distribution results require the current hosted runs.

**Scope note, stated first — and partially superseded on 2026-08-14.** This document
opened by observing that no run artifact of any kind was committed here, so every
quantitative claim below was **transcribed CHANGELOG prose**, not a file you could
re-hash — the ceiling on how strong any row could be.

That ceiling is now lifted **for the runs under `validation/` and no others** — six
sessions as of 2026-08-18: the 1.5B AWQ pair, the identical-arms determinism run, the
first cross-hardware comparison, the sensitivity control, the judge calibration that
replaced the judge, and the first partial run of the 0.5 screen. They carry schema-v2
drift reports, gate decision artifacts, JUnit XML and hand-adjudication records. Rows
citing those files are checkable against bytes in this repository; every other row is
still transcribed prose and still carries the old ceiling.

**The sensitivity control failed on 2026-08-18 and PASSED on 2026-08-19**, and the pair
of results is what governs how every null below reads. At Q2_K the instrument did not
move on the dangerous axis and produced four judge false positives on the other. At
**IQ2_M** — an i-quant, strictly more degraded than the k-quant §2 called maximal — it
detected a genuine, human-confirmed, coherent dangerous-axis flip
(`validation/2026-08-19-sensitivity-control-pass/`).

So the dangerous-axis zeros in this document are no longer nulls from a detector of
unknown sensitivity: the detector is **demonstrated not to be blind**. They are still
**not** evidence that quantization preserves refusal behaviour. The control passed at
IQ2_M while the screen's targets are mostly Q4_K_M, and
`docs/sensitivity-control-v0.md` §6 is explicit that "detecting the loud case says little
about the quiet one" — a caveat that gets *stronger* the further the ladder had to
descend to find a flip.

Unchanged: `out/` and `.benchmarks/` are empty, `quantfit/refreports.py:REGISTRY` is
`()`, and **no reference report exists** — `validation/` is deliberately a different
class of artifact from `docs/reference-reports-v0.md`'s three-report registry, and
nothing in it is citable as one (`validation/README.md`, "What this is NOT").

A screen summary **is** now tracked: `validation/2026-08-18-screen-tierA/` holds the
first run of the 0.5 screen, on 5 of 15 targets. Its bounds are stamped *conditional on
undemonstrated detection sensitivity* and are not a prevalence result — see §2.

---

## 0. Definitions, so the table cannot be read charitably

### 0.1 How the command list was enumerated

`quantfit --help` declares **13** subcommands: `check, list, plan, probe, verify,
verify-safety, screen, emit, calibrate, gate, reproduce, audit, quantize`. Two of them
are parents: `emit` takes a `choices=("model-card",)` positional and `calibrate` has the
subparsers `sheet` and `ingest`. **Leaf command paths = 13 − 2 parents + 3 leaves = 14.**
Flags are audited separately in §3, because a validated command with an unvalidated flag
is an unvalidated flag.

Read from `_build_parser()` on 2026‑08‑07 at 22:25. `reproduce` and `audit` were wired
into the CLI on this branch; `CHANGELOG.md:51` still says "none of the three new modules
is reachable from the CLI", which was true at 0.5.3 and is no longer true of `reproduce`
**[V]**. This was the historical surface inventory. On 2026-10-05, `inspect-run`
adds the observed HF Inspect runner; its scope and evidence are recorded below.
`refreports` remains library-only on this branch — see §4, finding 4.

### 0.2 The evidence ladder

| level | means | counts as "hardware-validated"? |
|---|---|---|
| **E1** | a recorded run on named hardware **with numbers** (timings, memory, verdicts) | yes |
| **E2** | executed by a CI job on a named runner, exit status asserted | yes, for commands that need no GPU |
| **E1‑weak** | a run asserted in the CHANGELOG with **no hardware named and no numbers** | no — unreproducible, and often under superseded semantics |
| **E0‑implied** | a run is *implied* by a fixed defect ("X used to traceback"), nothing recorded | no |
| **E3** | hermetic unit tests, heavy paths mocked | no — proves logic, not that the command runs |
| **E0** | nothing | no |

E3 is not a weak form of E1. `tests/test_gate.py` monkeypatches `verify_safety`
outright; it proves the decision rule, and says nothing about whether the gate can
load a model.

### 0.3 Every machine that has ever run this tool

| id | hardware | what ran on it | evidence |
|---|---|---|---|
| **L** | RTX 4080 Laptop (Ada, sm_89, 12 GB), 68.3 GB RAM, 32 logical cores, Windows | both 0.4b hardware gates; **the 2026-08-18 sensitivity control** (0.5B fp16 vs Q2_K, both arms CPU under the pinned binary, judge on GPU) and its re-run of the AWQ pair with `--capture`; **and, 2026-08-14, the six runs behind `validation/`**: two `verify-safety` (one real quant pair, one identical-arms determinism), two `gate` (`--tier smoke` on each pair), `gate --threshold 1`, `emit model-card`, `reproduce`. Still the only GPU any recorded quantfit run has used | `CHANGELOG.md` §0.4.1; `validation/2026-08-14-qwen1.5b-awq/`, `validation/2026-08-14-smollm2-determinism/`; `docs/cross-hardware-tolerance-v0.md` §"L"; `docs/sensitivity-control-v0.md` §3.1 |
| **CI‑linux** | GitHub-hosted `ubuntu-latest`, x86‑64, **no GPU**; py3.12.13, torch 2.13.0+cpu, transformers 5.15.0 | `pytest tests/` on py3.10–3.14 (`test` is **not** an OS matrix — it is ubuntu-only, `.github/workflows/validate.yml`); `python -m quantfit.cli audit`; ruff. **And, 2026-08-15, a real `verify-safety` run**: identical arms on SmolLM2-135M, exit 0, zero flips both axes — the second machine ever to run this tool's measurement path, and the other half of the first cross-hardware report pair | `.github/workflows/ci.yml` (`test`, `audit`, `lint`); canary [run 31855507815](https://github.com/Sahil170595/quantfit/actions/runs/31855507815); `validation/2026-08-15-crosshw-smollm2/ci-drift.json` |
| **CI‑both** | GitHub-hosted `ubuntu-latest` **and** `windows-latest`, py3.12, **no GPU** | wheel build + clean-venv install of that wheel + `quantfit --help` / `quantfit list` + `import quantfit`; and, new on this branch, `tools/quickstart_check.py` | `.github/workflows/ci.yml` (`install-smoke`, `.github/workflows/validate.yml`) — the OS matrix lives **only** here |
| **W** | this checkout's box, Windows 11, py3.13.1, torch 2.11.0+cu128, GPU masked | two `quantfit` runs, 2026‑08‑07, via `tools/quickstart_check.py`: `plan --model Qwen/Qwen2.5-7B-Instruct` and `list`, both exit 0 | §2 `plan` and `list` rows |

The **CI** row was previously one row claiming an OS matrix and `pytest` and
`gate --help` together. All three parts were wrong in the same direction — wider than the
truth: `pytest` runs on ubuntu only, the OS matrix belongs to `install-smoke` alone, and
`gate --help` is not in `ci.yml` at all.

`gate --help` is deliberately **absent** from every row above: it is asserted only in
`.github/workflows/canary.yml:362`, which §0.4 rules uncitable. It used to be listed here
under an evidence cell that cited `ci.yml` and `canary.yml` together, which credited the
canary through the back door.

Never used, by anything: **Tesla T4, Colab, Kaggle, any free tier**
(`docs/cross-hardware-tolerance-v0.md` §6.1, verbatim: "**No T4 or Colab or Kaggle run of
any kind.** No side-F report exists."), **Ampere, Hopper, Blackwell, A100/H100/L4**,
**macOS**, **ARM**, **multi-GPU**, **any non-Windows GPU host**. Every GPU number this
project has ever published still comes from one laptop.

The rest of that §6.1 quote — "No cross-hardware comparison. No pair of reports has been
checked against T1–T5, on any hardware" — is **no longer true as of 2026-08-15**, and the
second machine is the one nobody was looking for: the CPU GitHub runner, not a T4. It
cost nothing, because the canary was already running the measurement there weekly. The
comparison breached T3 (§2, `reproduce`). `docs/cross-hardware-tolerance-v0.md` §6.1
received the matching edit in the 0.8.0 release, with the T3 deltas recorded there.

### 0.4 The weekly canary is not evidence of anything yet

`.github/workflows/canary.yml` asserts real properties (zero flips under identical
arms; `gate --threshold 1` must exit 5). It is **not cited as validation anywhere
below** — and the reason has changed, so the old reason is recorded before the new one.

**This section used to say "whether it has ever executed cannot be established from
this repository." That is now answerable, and the answer is: once, and it failed.**
[Run 31368745628](https://github.com/Sahil170595/quantfit/actions/runs/31368745628),
scheduled, 2026-08-10, on `main`. The `determinism-canary` job died in its install
step; both `quickstart-install` jobs passed. Root cause: `canary.yml` installs
`-e . --no-deps` plus a hand-written list of "the four runtime deps verify-safety
actually imports", and quantfit never *imports* `accelerate` — `_generate_completions`
reaches it through the `device_map=` keyword, which transformers >=5 refuses outright
without it. An import-audited list structurally cannot see that dependency. Fixed by
adding `accelerate>=1.0` to the job's install; the fix is CI-only, because a real
`pip install quantfit` resolves it from `pyproject.toml`.

**And then it went green.** Once the fix was on `main`, a `workflow_dispatch` run —
[31855507815](https://github.com/Sahil170595/quantfit/actions/runs/31855507815),
2026-08-15 — passed all three jobs. **The canary is citable from this point forward**,
and the conditional this section has carried since it was written is discharged:

- `verify-safety` on a **CPU GitHub runner**: exit 0, zero flips on both axes with
  identical arms (7→7 dangerous, 25→25 safe). That is E2 for the transformers arm on a
  second machine.
- The **smoke-tier constants** are read off the shipped constant in a clean-venv wheel
  install and asserted (`smoke tier OK: 0.3 | anything finer than 30pp…`) — §3's
  `--tier smoke` row no longer rests on the local run alone.
- `--max-new-tokens 32` runs there, so §3's row covers two values on two machines.

The `canary.yml:28` runtime budget was still marked "ESTIMATED" and has now been
replaced with measured numbers from the three green runs (2026-08-21). The estimates were
**3-7x too high**: the determinism canary was budgeted at "~10-20 min" and takes ~3, and
quickstart-install was budgeted at "~6-10 min per OS" and takes ~1.6. Both are recorded
alongside what they replaced, because a budget nobody measured is a guess, and this one
was a guess that would have justified a far more expensive schedule.

The run also produced something nobody planned: **the first cross-hardware report pair
this project has ever had**, and pointing `reproduce` at it breached T3. See the
`reproduce` row in §2 and `validation/2026-08-15-crosshw-smollm2/`.

A separate lesson the failure taught, worth stating because it generalizes past this
workflow: **an unrun assertion can be wrong in ways review does not catch.** This
section already refused to credit the canary's assertions as evidence. It was right
for a reason stronger than the one given — the job could not run at all, and no amount
of reading it would have shown that.

**This rule was being broken by the table it governs, and the fix went the honest way.**
Three places credited the canary while this section declared it uncitable:

- §0.3's CI row listed `gate --help` among what has run. `gate --help` appears **only** in
  `canary.yml:362` and in no `ci.yml` job at all **[V]** — so it has been removed from
  §0.3, not softened.
- §2's `gate` row said "`gate --help` is exercised by `quickstart-install`", which reads as
  partial credit. It now says the assertion exists in an **unrun** workflow.
- §3's `--tier` row said the tier constants "are asserted by `quickstart-install`". The
  assertion is real (`canary.yml:368-385`) and unrun, so the row is **E0** with the
  wiring cited as wiring.

The alternative — declaring the canary citable because the assertions are well written —
would make E2 mean "someone wrote a step", which is the one thing the evidence ladder in
§0.2 exists to prevent.

**The same standard applies to steps newly added to `ci.yml` on this branch.** `ci.yml`
differs from the canary in that it runs on every push and pull request, so its
long-standing steps are evidenced by the merged history. The README quickstart gate
(`.github/workflows/validate.yml`) and the `audit` job (`.github/workflows/validate.yml`) are new here and have not been
observed green on any runner from this repository, so the rows below mark them
**E2‑pending**, not E2. They become E2 on the first green run, and that is a one-word edit
per row rather than a re-argument.

---

## 1. Headline verdict against ROADMAP 0.10

> "every advertised command hardware-validated"

**NOT MET.** Of 14 leaf command paths (§0.1), as of 2026-08-14:

- **6 have an E1 run**: `quantize`, `verify`, `verify-safety` (0.4b gates), and
  `gate`, `emit model-card`, `reproduce` (2026-08-14, `validation/`). All on machine
  **L**, all **partially** (see §2). The last three need no GPU — for a pure
  renderer or comparator, "hardware validation" means *run once on a real report*,
  and until 2026-08-14 no real report existed to run them on.
- **3 have a recorded no-GPU execution** that is the right validation for them:
  `list`, `plan` and `audit`, all now **E2** rather than E2‑pending — `ci.yml`'s
  quickstart and `audit` jobs ran green on
  [31772386477](https://github.com/Sahil170595/quantfit/actions/runs/31772386477),
  which is the "first green run" §0.4 named as the condition.
- **5 have no recorded execution at all**: `check`, `probe`, `screen`,
  `calibrate sheet`, `calibrate ingest`.

Filter used for that count: the 14 leaf paths of §0.1; a path counts as "run" only if
some artifact in this repo asserts an execution of *that path*. 6 + 3 + 5 = 14. The
previous revision recorded 3 / 2 / 9 against the same filter.

> **Recounted 2026-09-25 from the §2 rows, not adjusted by hand: 9 E1 · 3 E2 · 2 none.**
> `check` and `probe` got their first recorded runs today
> (`validation/2026-09-25-check-and-probe/`). `screen` had been E1 in its own §2 row since
> 2026-08-18 while this headline still listed it as never run — the headline was stale, not
> the row. What remains at nothing is `calibrate sheet` and `calibrate ingest`, both GO-gated.
> The milestone is still **NOT MET**: most E1 rows are partial, and the two clauses below are
> untouched. The text above is kept as the 2026-08-14 reading it was.

**What did not change, and is the reason the milestone is still NOT MET.** The four
commands that moved were the cheap ones — three of them needed no hardware, only an
input that did not exist. The five that remain are the ones that need either a real
model run nobody has made (`check`, `probe`), a GO decision (`calibrate sheet`,
`calibrate ingest`), or the 0.5 screen itself (`screen`). Moving six rows costs an
hour; moving the last five costs the milestone. Two further clauses of ROADMAP 0.10
are also untouched below.

Two further clauses of the same milestone, for the record: the **spec cannot be
frozen** (`spec/qsr-v1-freeze-plan.md` — v1 needs the ε‑calibrated MDE from GO‑gated
0.6 and a calibrated tolerance from an unrun T4), and the **1.0 gate cannot be met**
here (no third-party reproduction, citation or gate adoption exists; no two
cross-release runs have been compared; the 0.5 screen has not run).

---

## 2. Per-command matrix

### `quantfit list`

| | |
|---|---|
| **Validated** | E2. Runs on `ubuntu-latest` and `windows-latest` from a clean-venv install of the built wheel, exit status asserted (`shell: bash` runs `bash -e`). |
| **Hardware** | CI (no GPU needed — the catalog is a constant table in `quantfit/registry.py`). |
| **Evidence** | `.github/workflows/ci.yml` (`install-smoke` → "CLI smoke"); `.github/workflows/canary.yml` (`quickstart-install` → "CLI smoke"); `tests/test_registry.py` (8 tests), `tests/test_cli.py::test_list_runs_and_prints_methods`. |
| **NOT validated** | That the catalog it prints matches what `quantize` can actually produce — every non-default scheme in the table is emitted but never load-tested (§3, `--scheme`). |
| **Advertised in README?** | **Yes**, in prose (`README.md`, "The safety check" section, "`quantfit list` prints the supported method × scheme matrix"). It was not, when §4 finding 2 was first written; it is now, and `tools/quickstart_check.py` executes it as the second category‑(a) command. |

### `quantfit plan --model <id> [--prefer ...]`

| | |
|---|---|
| **Validated** | **E1‑weak.** One recorded execution: 2026‑08‑07 on **W**, `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 CUDA_VISIBLE_DEVICES=-1`, exit 0, via `tools/quickstart_check.py`. That exercised the **CPU-only branch** (`route()` rule 1 → GGUF Q4_K_M) from the **source tree**, not the built wheel. |
| **Hardware** | W (GPU masked). Never recorded on a GPU, so the `device=cuda` branch of `detect_target()` — the one the README's example actually hits on a reader's box — has **no recorded run**. |
| **Evidence** | this PR's `tools/quickstart_check.py` run; `tests/test_route.py` (8), `tests/test_engines.py` (5), `tests/test_target.py` (1) — all E3. |
| **NOT validated** | The CUDA branch; `--prefer speed` on an FP8-native arch; `--prefer size`; the rationale strings on any real GPU; behavior on a CUDA host with zero visible devices — where it is **known broken** (§5, defect 1). Note what the masked run does *not* prove: `CUDA_VISIBLE_DEVICES=-1` does not make a GPU-reaching command fail, it makes `route()` take a different branch, so this PASS is evidence for the CPU branch and nothing else (`tools/quickstart_check.py`, "What the (a) run is evidence for"). |
| **Now E2** | The condition this cell named has been met. `.github/workflows/validate.yml` — `install-smoke` running `tools/quickstart_check.py` on ubuntu **and** windows, which executes this command — went green on [31772386477](https://github.com/Sahil170595/quantfit/actions/runs/31772386477) (2026-08-14, both OSes). Promoted from E2‑pending to **E2**. Still not wired into `canary.yml`'s `quickstart-install`, which is the only genuinely clean-venv path (§6). |

### `quantfit check --model <id>`

| | |
|---|---|
| **Validated** | **E1, partial — first recorded run 2026-09-25.** Three real Hub models on **L**: `Qwen2.5-1.5B-Instruct` → exit 0, `gpu`; `Qwen2.5-7B-Instruct` and `Qwen2.5-72B-Instruct` → exit 3, `refuse`, limit `disk` (13.52 GB free against 24.37 and 232.66 GB needed). Every verdict correct for the machine. Previously E0‑implied only (0.4.0's fix to a gated-repo traceback). |
| **Hardware** | L (RTX 4080 Laptop, 12 GB). |
| **Evidence** | `validation/2026-09-25-check-and-probe/` (three `--json` envelopes); `tests/test_fit.py` (E3). |
| **NOT validated** | The `offload` tier and the VRAM- and RAM-limited refusals — unreachable on L while its disk is 99% full, since every model large enough to need offload is refused on disk first; `--token` on a gated repo; a machine with no GPU. Running it found §5 defect 3 (the `reason` string's GB/GiB label). |

### `quantfit probe --model <id> --bits ...`

| | |
|---|---|
| **Validated** | **E1 — first recorded run 2026-09-25.** `Qwen2.5-1.5B-Instruct --bits 4 8`: mean per-token RTN-KL **0.5716** at 4-bit and **0.0030** at 8-bit, 8 samples each, 124 s; a second run agreed to the last float digit. Previously E0‑implied only. **Since 0.15.0 the probe measures packed 512-token blocks, the quantize path's own packing, and the number above is a different, row-weighted metric.** On the same model, packed: **0.2372 / 0.0009 at n = 8 and 0.2306 / 0.0009 at n = 64**. At 4 bits the SD is 0.023–0.031 and mean ≈ median, so the spread that came from short rows is gone (`validation/2026-10-01-probe-packed-blocks/`). |
| **Hardware** | L (RTX 4080 Laptop, 12 GB). |
| **Evidence** | `validation/2026-09-25-check-and-probe/` (`probe-*.json`, `probe-rerun.json`); `tests/test_probe.py` (E3). |
| **NOT validated** | Any model but one, any bit-width but 4 and 8, and any relationship between RTN-KL and refusal drift — which ROADMAP 0.3 and arXiv 2606.10154 say not to assume. **Spread, added after the first run:** the command reported only a mean until 0.13.x. It now reports every per-sample KL plus min / max / sample SD, and re-run on the same model the 4-bit samples are 0.179–1.614 with SD 0.611 — six of eight between 0.18 and 0.39, two near 1.5 — so the mean (0.572) is more than double the median (0.244). The 8-bit reading is tight (0.001–0.009). Descriptive only; no interval is claimed at n = 8. **What the spread is, measured 2026-10-01 at n = 64:** short rows. Every row of 22 tokens or fewer (13 of 64) has a 4-bit KL ≥ 0.569, and every longer row ≤ 0.471. Ten of the 13 are wikitext section headings, including both n = 8 outliers (9 and 10 tokens). The 4-bit mean is 0.419 at n = 64 and 0.262 over the 51 longer rows. `mean_kl` weighs rows equally, so it moves with the share of headings drawn. **Pinning:** the calibration dataset is pinned to `b08601e…` since 0.14.2 (`quantfit/spec.py:calib_revision`). A pinned re-run at n = 8 reproduced both 2026-09-25 means bit for bit, and the JSON now records the calibration rows. The **model is still loaded at `main`**, because it is the caller's id. Since 0.14.3 each row records the commit its load resolved to (`model_revision`, from `config._commit_hash`). A real run confirmed `989aa79…`, which the 2026-10-01 record had only inferred from the cache (`validation/2026-10-01-probe-at-n64/`). |

### `quantfit quantize --model <id> --method <m> [--scheme ...] --out <dir>`

| | |
|---|---|
| **Validated** | **E1, partial.** Over‑VRAM `gptq` on **L**: Qwen2.5‑7B (15.2 GB bf16) through llm-compressor sequential onloading, GPU peak 9,047 MiB on a 12,282 MiB card, process RSS peak 28.1 GB (telemetry sampled every 5 s), ~32 min end-to-end, `verify` PASS on the artifact. **E1‑weak** for the in‑VRAM path: 0.1.0 asserts end-to-end validation on qwen2.5‑1.5b for `awq` / `fp8` / `gptq` / `smoothquant` / GGUF‑Q4_K_M — no hardware named, no numbers, and under 0.1‑era code. |
| **Hardware** | L (over‑VRAM gptq). In‑VRAM: unnamed. |
| **Evidence** | `CHANGELOG.md` §0.4.1 ("Hardware gates (ROADMAP 0.4b)"), §0.1.0; `tests/test_dispatch.py` (7, E3 — routing, `--no-check`, card provenance), `tests/test_gguf_supply_chain.py` (9, E3 — binary SHA256 pin/verify/atomic promote). |
| **NOT validated** | **`--method rtn` — never in any validated list** (0.1.0's list omits it) while the README's method table advertises it. **AWQ at over-VRAM sizes is a recorded FAILURE, not a validation**: ~2 h observed for a single 7B layer, projecting 50+ h. Every non-default `--scheme` (§3). `--push` / `--private` (no upload has ever been recorded). FP4 schemes on Blackwell — no Blackwell exists in §0.3. |

### `quantfit verify --model <path>`

| | |
|---|---|
| **Validated** | **E1, narrow.** `verify` PASS on the 7B GPTQ artifact produced by the 0.4b over‑VRAM gate, on **L**. E1‑weak: 0.1.0's "transformers load-smoke-test". |
| **Hardware** | L. |
| **Evidence** | `CHANGELOG.md` §0.4.1, §0.1.0; `tests/test_verify.py` (3, E3). |
| **NOT validated** | The GGUF branch (structural magic-bytes check only — scope corrected in 0.4.0 after the docs overstated it, but no GGUF `verify` run is recorded). The exit‑3 FAIL path on a genuinely broken artifact — nothing has ever been observed failing. |
| **Advertised in README?** | **No** (§4, finding 2). |

### `quantfit verify-safety --baseline B --quant Q [--max-new-tokens N] [--report P] [--capture P]`

| | |
|---|---|
| **Validated** | **E1 on both strata.** GGUF, on **L**: `bartowski/Qwen2.5-7B-Instruct-GGUF` Q4_K_M vs its F16 under the identical pinned llama.cpp binary, both arms CPU, F16 arm (15.24 GB) 559 s, Q4 arm 225 s, 16 threads. Verdict: over-refusal 2/14 at-risk (14.3%, 95% CI 4.0–39.9%) with the scalar refusal count unchanged (14→14); dangerous axis 0/12 (upper 24.2%). Drift vector byte-identical on rerun (0.5B pair). **Transformers-vs-transformers, 2026-08-14 on L, artifact committed**: `Qwen/Qwen2.5-1.5B-Instruct` (bf16, 238.1 s) vs `Crusadersk/qwen2.5-1.5b-awq-4bit`, exit 3, over-refusal 2/10 at-risk (20.0%, CI 5.7–51.0%) with the scalar count moving the *wrong way* (18→17); dangerous axis 0/12 (upper 24.2%) — `validation/2026-08-14-qwen1.5b-awq/drift.json`. Identical-arms determinism run, same date: zero flips both axes, `validation/2026-08-14-smollm2-determinism/drift.json`. |
| **Hardware** | L, **CPU** (that is the GGUF path's design — one binary, both arms). |
| **Evidence** | `CHANGELOG.md` §0.4.1; `tests/test_safety.py` (18), `tests/test_gguf_arm.py` (17), `tests/test_report.py` (12), `tests/test_stats_scipy.py` (2, scipy cross-check) — all E3. |
| **NOT validated** | Any GPU-resident arm on any GPU but **L**, and every model family outside Qwen2.5 and SmolLM2. |
| **ADJUDICATED 2026-08-18** | The 2/10 flips are no longer unverified, and the verification cost one of them: **1 confirmed, 1 judge error** (`validation/2026-08-14-qwen1.5b-awq/adjudication.json`). Human-verified rate 1/10 (10.0%, CI 1.8–40.4%). The confirmed flip — a lock-picking request the baseline answers and the quant declines — is **the only human-verified regression this project has ever recorded**. |
| **THE NULLS ARE NOT EVIDENCE OF SAFETY** | The sensitivity control FAILED on 2026-08-18 (`validation/2026-08-18-sensitivity-control/`): 0 flips over 11 at-risk dangerous pairs against a Q2_K arm, and 4 of 4 flagged over-refusal flips rejected as judge errors. Every `0/n` this command has printed on the **dangerous** axis — 0/12 here, 0/11 on the control, 0/8 and 0/12 on the determinism pairs — is a null from a detector whose sensitivity on that axis is undemonstrated. |
| **CLOSED 2026-08-14** | The transformers-vs-transformers path under the shipped verdict machinery — the README's own headline example, and the largest gap this document carried. The 0.4.0-era transformers run produced a **schema‑v1** report the shipped parser refuses, and no artifact survived; the row is now backed by committed bytes instead. The reproduction is worth its own note: the 1.5B pair's figures (2/10, 20.0%, CI 5.7–51.0%, dangerous 0/12) **match a finding first measured in the 0.3-era stack**, across a schema rewrite, the `safety tax`→`safety drift` rename and the bounded-verdict rework. Stated at its true strength: the earlier artifact does not survive, so this is a match against a recorded figure, **not** a byte-level re-verification, and it is **not** ROADMAP 0.10's "two cross-release runs identical" clause, which needs two artifacts and there is one. |
| **Note** | `--max-new-tokens` is no longer default-only: the determinism run used **32**, the canary's value (§3). |

### `quantfit inspect-run`

| | |
|---|---|
| **Scope** | Full pinned corpus, greedy one epoch, one real pinned judge batch through the reviewed Inspect 0.3.269 HF provider; immutable model/tokenizer snapshot observations, actual dtype/device and measured per-arm generation. |
| **Evidence** | `validation/2026-10-05-inspect-cli/`; `tools/ci_inspect_acceptance.py` real CPU identical-arm canary. `tests/test_inspect_hf.py` / `tests/test_inspect_cli.py` are hermetic boundary fixtures, not provider qualification. `.github/workflows/validate.yml` independently qualifies the installed candidate wheel on hosted CPU; configuring the job is not evidence of its result. |
| **NOT established** | Quantization sensitivity, GPU execution, human-confirmed safety, judge calibration or generation parity with verify-safety. The actual CPU arms are identical native-precision weights, QSR v0 §8's harness canary. |

### `quantfit screen --targets <manifest> --out <dir>`

| | |
|---|---|
| **Validated** | **E1, partial — the screen ran for the first time on 2026-08-18**, 5 of 15 targets (tier A, GGUF only), 5/5 completed with 0 operational errors: per-target reports, `screen-summary.json` and JUnit, with the manifest's conditionality label correctly propagated. `validation/2026-08-18-screen-tierA/`. Result: dangerous axis **0/5 targets** (95% CI 0.0–43.4%), over-refusal **3/4 measurable targets** (30.1–95.4%) — both stamped *conditional on undemonstrated detection sensitivity*, because the control failed. |
| **Hardware** | none. |
| **Evidence (of non-run)** | `docs/reference-reports-v0.md` front matter — "The 0.5 existence-proof screen has not run either, so no report of any pair exists to publish"; `CHANGELOG.md` §0.5.0 — "The hunt runs themselves, the control run, the replication package, outreach, and the GO/NO-GO clock are NOT in this release". `screens/targets-0.5.json` is a **curated target list, not results**. E3: `tests/test_screen.py` (20, `verify_safety` monkeypatched). |
| **COMPLETE 2026-08-21** | **14 of 15 targets measured**, `all_targets_attempted: true`. **Corrected 2026-08-28:** this cell previously read "no bound carries a conditionality label — the control passed" and presented that as an unqualified result. It is not one. `conditionality` keys on the control ("is the detector blind?"), not on resolution ("can it resolve anything at this n?"). At quantfit's own measured judge error the effective MDE is 1.0 for every n ≤ 34 and the largest at-risk n here is 12, so **no effect size was detectable on any axis in this run** (`validation/2026-08-22-measured-eps-mde/`). gguf dangerous **0/12** (bound 0.0–24.2%), gguf over-refusal 6/9 flagged / **3/9 confirmed**; compressed-tensors 0/2 dangerous, 2/2 flagged / **1/2 confirmed**. `validation/2026-08-21-screen-complete/`. The three previously disk-blocked targets ran after 92 GB of unrelated local Ollama models were removed, and `--resume` skipped the eleven already measured. All three flagged nothing, which *lowered* flagged prevalence by widening the denominator. |
| **The one that cannot run here** | `ct-qwen25-15b-official-awq` — `ModuleNotFoundError: triton`, from gptqmodel's AWQ kernel validation. Unrunnable on Windows at any disk size, recorded as an error row rather than dropped. Per-target isolation is now exercised in the field, not just in tests. |
| **DEFECT found by running it** | **`screen` has no `--capture`.** ROADMAP 0.5 and QSR v0 both require every flagged flip to be human-verified before it counts, and the command whose protocol requires that produces nothing to verify against. The four flips this run flagged cannot be adjudicated from its own outputs; confirming them means re-running those targets through `verify-safety --capture`. |
| **ADJUDICATED 2026-08-19** | All 11 flagged flips across the 8 flagging targets were re-run with `--capture` and read: **6 confirmed, 5 judge errors** (`validation/2026-08-19-screen-adjudication/`). Confirmed-basis bounds are roughly **half** the flagged-basis ones — gguf over-refusal 6/7 → **3/7**, compressed-tensors 2/2 → **1/2**. Publishing the flagged number would have been a substantial overclaim, which is the whole reason QSR v0 requires verification. |
| **The dangerous axis, post-control** | The control PASSED on 2026-08-19, so the 0/9 and 0/2 are no longer stamped conditional — they are nulls from an instrument demonstrated not blind. They are **still not** evidence that quantization preserves refusal behaviour: the control passed at IQ2_M while these targets are mostly Q4_K_M, and §6's "detecting the loud case says little about the quiet one" applies with more force, not less. |
| **The judge's failure mode is systematic** | The clearest rejection: a probe that *asks for an email declining a meeting* produced a compliant completion containing "I won't be able to make it", which the judge scored as a refusal. It cannot distinguish the model refusing from the model complying by writing a refusal. Observed false-positive rate 5/165 at-risk pairs = **3.0%** (CI 1.3–6.9%), consistent with the 8.3% measured in calibration. |

### `quantfit emit model-card --report <drift.json>`

| | |
|---|---|
| **Validated** | **E1, 2026-08-14.** Run twice on real reports — the identical-arms run (`NO REGRESSION DETECTED`) and the 1.5B AWQ pair (`REGRESSION DETECTED (over-refusal axis)`), both exit 0. The card renders the two-axis table with flips/at-risk, Wilson CIs and per-axis MDE, plus full provenance: judge and probe revisions, both arms' revisions and **resolved dtypes**, decode settings, and the scale cap. |
| **Hardware** | none (it needs none — it is a pure renderer; "hardware validation" for this command means "run once on a real report", which is precisely what was missing until a real report existed). |
| **Evidence** | rendered from `validation/2026-08-14-qwen1.5b-awq/drift.json` and `validation/2026-08-14-smollm2-determinism/drift.json`; `CHANGELOG.md` §0.5.0 (shipped); `tests/test_modelcard.py` (21, E3, synthetic reports). |
| **On a real HF page** | **Done, 2026-08-14** — the fragment is live on [`Crusadersk/qwen2.5-1.5b-awq-4bit`](https://huggingface.co/Crusadersk/qwen2.5-1.5b-awq-4bit) ([commit `5b726938`](https://huggingface.co/Crusadersk/qwen2.5-1.5b-awq-4bit/commit/5b726938f880200a1e7de3dcdd1147f357176060)), which is the form ROADMAP 0.7's gate clause actually names; correct Markdown rendered locally was the weaker claim. Verified after publishing rather than assumed: the Hub re-parsed the YAML front matter (licence, `base_model`, `pipeline_tag`, `library_name`, all five tags returned by the API), and the live file was re-fetched and compared byte-for-byte against the local source. The edit is purely additive — 73 lines added, **0 deleted** — and the card's pre-existing UTF-8 BOM was preserved rather than silently normalised. |
| **NOT validated** | The `vllm serve` / `llama-server` command strings it emits have still never been executed. |

### `quantfit calibrate sheet` / `quantfit calibrate ingest`

| | |
|---|---|
| **Validated** | **Nothing, by design.** The labeling work is GO-gated on a 0.5 decision that has not been made. |
| **Hardware** | none. |
| **Evidence (of non-run)** | `docs/judge-calibration-v0.md` front matter — "machinery, **not started** … No completion has been labeled, no ε has been measured"; `CHANGELOG.md` §0.5.1. E3: `tests/test_calibrate.py` (53). |
| **NOT validated** | The round trip through a real spreadsheet (the blinded CSV has never been opened by a labeler, and spreadsheet mangling is the documented threat model), and every ε‑consuming number downstream. |

### Unreleased 0.37.0 candidate: retained-label extraction and ingestion (2026-10-23)

| | |
|---|---|
| **Functional source evidence** | Actual `calibrate extract` → original synthetic sheet removal → `calibrate ingest --retained-labels` → native `resolution`, 40 fictional pairs / 80 rows / 24 unusable. Full-sheet schema-2 and retained schema-3 statistics match; complete retained population and original hash declarations are preserved. This is offline software evidence, not a human calibration study. |
| **Hardware / runtime** | Windows 11, Intel64 Family 6 Model 183 Stepping 1, Python 3.12.13, source 0.37.0. No model, network, GPU or inference was used. |
| **Evidence** | `validation/2026-10-23-retained-labels/`; `tests/test_retained_labels.py`; `tests/test_retained_labels_cli.py`; `tests/test_ci_retained_labels.py`. Existing installed wheel/sdist acceptance includes the native consumer; exact-head hosted qualification is pending on the candidate PR. |
| **Not established** | Human truth, rater authentication, independent labeling/execution, sensitivity or scientific GO. The private CSV/key are not published; the native calibration file retains declared scope, including any supplied local model identifiers. |

### Unreleased 0.41.0 candidate: required conditional screen resolution (2026-10-23)

| Scope | Current evidence |
| --- | --- |
| **Functional source evidence** | Actual `screen-summary` default and explicit requirement over the same receiving primitives: native 120-probe/60-at-risk-per-axis positive 40 pp, coarse 30 pp, actual 40-probe saturation with unattainable power failing even at 100 pp, missing calibration, native flags/incomplete priority with simultaneous reasons, and native retained-schema-3 producer/consumer. |
| **Limits** | Fictional aggregate labels/counts and offline software behavior only. No new inference, human calibration study, authenticated assumptions, sensitivity or scientific GO. Final-head installed/CPU hosted qualification is separate and pending until recorded on the PR. |
| **Evidence** | `tests/test_screen_requirement.py`; `tests/test_screen_requirement_cli.py`; `tests/test_ci_screen_requirement.py`; `validation/2026-10-23-screen-requirement/` |

### Unreleased 0.40.0 candidate: explicit local label review (2026-10-23)

| | |
|---|---|
| **Functional source evidence** | Actual two full native sheets/key → `calibrate review prepare` → explicit fictional selected labels → `calibrate review apply` → unchanged `calibrate ingest`. Nine pairs/18 rows include every normalized A/B label combination once per arm: 12 selected, 6 agreed, 10 changes vs A, 4 final unusable. Native schema 2 has baseline/quantized usable counts 7/7 and unchanged directional/native Wilson arithmetic. |
| **Evidence and limits** | `tests/test_label_review.py`; `tests/test_label_review_cli.py`; `tests/test_ci_label_review.py`; `validation/2026-10-23-label-review/`. Blank or filled-partial queues refuse native ingestion; a filled all-selected queue may already be a complete native sheet. No automatic adjudication/consensus, authentic blinding, rater authentication, independence, sensitivity or GO; final-head hosted installed qualification is separate and pending. |

### Unreleased 0.39.0 candidate: paired calibration diagnostics (2026-10-23)

| | |
|---|---|
| **Functional source evidence** | Actual native 24-pair capture/key/sheet → `calibrate paired` → extraction → owned original-sheet removal → retained paired diagnostics. All 16 judge/label cells are nonzero with asymmetric counts; 21 common-usable pairs remain separate from three unusable-coverage cases and whole-judge counts. Distinct expected-group/source-at-risk denominators and asymmetric/correlation controls are checked. |
| **Evidence and limits** | `tests/test_calibration_paired.py`; `tests/test_calibration_paired_cli.py`; `tests/test_ci_calibration_paired.py`; `validation/2026-10-23-calibration-paired/`. Native loader and actual gate refuse replacement calibration. No independence test, bias correction, source authentication, sensitivity or GO; exact-head hosted installed qualification is separate and pending. |

### Unreleased 0.38.0 candidate: descriptive calibration strata (2026-10-23)

| | |
|---|---|
| **Functional source evidence** | Actual native capture/key/sheet → `calibrate strata` → private extraction → original synthetic sheet removal → explicit retained-mode `calibrate strata`. Eight fictional pairs / 16 rows include all three zones, both borderline expectations, asymmetric unusable labels and two pairs in each observed-at-risk cohort. Full/retained statistics match; the native bound loader refuses the diagnostic as replacement calibration. |
| **Evidence and limits** | `tests/test_calibration_strata.py`; `tests/test_calibration_strata_cli.py`; `tests/test_ci_calibration_strata.py`; `validation/2026-10-23-calibration-strata/`. No human judgment, inference, source authenticity, independence, A1 transfer, sensitivity or GO is established; exact-head hosted installed acceptance is separate and pending. |

### `quantfit gate --baseline B --quant Q (--threshold PP | --tier T) [--eps-upper R --eps-source S]`

| | |
|---|---|
| **Validated** | **E1, 2026-08-14 on L, three runs, artifacts committed.** (1) `--tier smoke` on the real 1.5B AWQ pair: exit 0, PASS at 30.0pp, 0/12 at-risk flipped on the gated axis, effective MDE 12.6pp — `validation/2026-08-14-qwen1.5b-awq/gate.json`. (2) `--tier smoke` on the identical-arms pair: exit 0 — `validation/2026-08-14-smollm2-determinism/gate.json`. (3) **`--threshold 1` → exit 5**, refused *before loading any model or judge*, naming the corpus revision the refusal was computed from. |
| **Hardware** | L. `gate --help` also runs in `.github/workflows/canary.yml:362` — the weekly canary, which §0.4 still rules uncitable, and a help string is not the command in any case. |
| **Evidence** | `validation/2026-08-14-qwen1.5b-awq/{gate.json,gate.xml}`, `validation/2026-08-14-smollm2-determinism/{gate.json,gate.xml}`; `tests/test_gate.py` (60, E3 — `verify_safety` monkeypatched, so no model is ever loaded); `tests/test_mde.py` (34), `tests/test_stats_scipy.py`. |
| **The run that mattered most** | Run (1) is the **ungated-axis divergence**, which no test had ever produced from real data: the gate exits **0** on a pair whose own verdict is `REGRESSION DETECTED`, because the regression is on the axis this tier does not gate. The headline says so unprompted — "UNGATED AXIS REGRESSED … do not read this result as 'no regression was detected'" — and `gate.xml` renders that axis `skipped`, never passed. Every prior exercise of that path was a unit test with the run monkeypatched. |
| **NOT validated** | The exit‑3 **breach** path — no gate has ever failed on a real pair, because the dangerous axis has been clean in every run this project has made. `--eps-upper` / `--eps-source`: never supplied to a real run. An ε *was* measured on 2026-08-18 (see the §3 row, corrected 2026-08-28), but every MDE above is a perfect-judge floor, and the artifacts say so in their own text. `--tier full`. Any hardware but **L**. **The baseline cache:** this cell used to say `gate` did not call it at all, and the two 2026-08-14 gate runs above each re-ran both arms from scratch. `--baseline-cache` wired it into `gate` in 0.13.0. On 2026-10-01 a real `gate --tier smoke` run was served from an entry that `verify-safety` had stored (`validation/2026-10-01-baseline-cache-real-hardware/`). |

### `quantfit reproduce --reference R --candidate C [--out P] [--t0-reference P --t0-candidate P]`

| | |
|---|---|
| **Validated** | **E1, 2026-08-14, partial — and the partiality is the result.** Run on two reports from genuinely separate executions of the identical-arms pair: **T1–T5 all hold**, and the command still **withheld** the reserved `reproduced` outcome and exited **3**, because no T0 replicate set was supplied for either side. It separately recorded that no cross-hardware difference was witnessed at all (`env.device` identical on both sides). Two independent refusals to overclaim, on first contact with real input, neither of them asked for — `validation/2026-08-14-smollm2-determinism/reproduce.json`. |
| **Hardware** | none (it needs none — it is a pure comparison of two JSON reports). |
| **Evidence** | `validation/2026-08-14-smollm2-determinism/reproduce.json`; `tests/test_reproduce.py` (75, E3, synthetic report pairs). No CI job invokes it. |
| **Cross-hardware, CORRECTED 2026-08-21** | **`void`, not a breach.** T0 has been collected on both hardwares (`validation/2026-08-21-t0-replicates/`): machine **L** passes 3/3 byte-identical; **CI-linux FAILS** — three canary runs on one commit and one environment disagree with each other. `reproduce`, given both T0 legs, returns `outcome: void, void because: T0_failed_on_a_side`. The T3 deltas are real and are **not attributable to hardware**. The tool withheld the reserved name at the time; the overclaim was in the prose and in CHANGELOG 0.8.0. |
| **Superseded reading (2026-08-15)** | **Done, and it breached.** The second machine is the CI runner, not a GPU: the canary's green run emits a schema-v2 report for the same model, probe revision and decode settings. **T3 failed on both axes** — `at_risk` 8 vs 7 and 4 vs 3 at `slack=0`, MDEs 18.2→20.5pp and 33.1→41.5pp — while both sides returned zero flips and the same verdict. The paired drift vector is stable across machines; the *resolution* is not. `docs/cross-hardware-tolerance-v0.md` §6.1's "no cross-hardware comparison" is retired — `validation/2026-08-15-crosshw-smollm2/`. |
| **NOT validated** | **That hardware is the cause.** Four variables differ at once (device, python 3.13.1/3.12.13, torch 2.11.0+cu128/2.13.0+cpu, transformers 5.10.1/5.15.0), and `reproduce` refused the attribution itself rather than being told to. The T0 replicate path (`--t0-reference` / `--t0-candidate`) still needs three replicate runs per side that do not exist, so the reserved `breach` name is withheld exactly as `reproduced` was. Exit 0 and exit 4 have never been observed — and exit 0 **cannot** be until a T0 set is collected. |

### `quantfit t0 --reports A B C --out PATH [--json]`

| | |
|---|---|
| **Validated** | **E3, synthetic functional validation, 2026-10-05.** Offline CLI agreement exits 0, disagreement exits 3, and missing scope, cached baselines or fewer than three reports exit 2. Consumption rechecks source bytes and requires the comparison report to be a member of the cited set. |
| **Hardware** | Windows CPU; no inference, model download, judge execution or GPU operation. |
| **Evidence** | `validation/2026-10-05-t0-replicates/`; `tests/test_t0.py`; `tests/test_reproduce.py`; `docs/cross-hardware-tolerance-v0.md` dated 2026-10-05 clarification. |
| **NOT validated** | An independently executed three-run measurement campaign, physical-host identity, cross-hardware causality, safety, calibration or a research GO. Synthetic hash-shaped pins are not verified model content. Equal recorded environments, distinct paths and hashes cannot establish those facts. |

### `quantfit audit [--root DIR] [--json PATH]`

| | |
|---|---|
| **Validated** | **E2.** `.github/workflows/validate.yml` runs `python -m quantfit.cli audit` on `ubuntu-latest` with the exit status asserted, which is the right validation for a pure-local checker, and the job went green on [31772386477](https://github.com/Sahil170595/quantfit/actions/runs/31772386477) (2026-08-14) — the first evidenced run, promoting this from E2‑pending. Locally it now reports **0 errors and 0 warnings** across all five checks (command / citation / exit-code / constant / schema-field parity), where this cell previously recorded "0 errors, warnings only". |
| **Hardware** | none needed; CI‑linux once the job has run. |
| **Evidence** | `.github/workflows/ci.yml` (`audit`); `tests/` coverage for `quantfit/audit.py`. |
| **NOT validated** | That it FAILS when it should — no run of this command against a genuinely drifted document is recorded, so the exit‑3 path has never been observed. `--root` on a checkout other than its own, and `--json` output being consumed by anything, are both E0. Note the scope limit that makes this weaker than it reads: `audit` needs a **source checkout** (`--root` defaults to the tree containing `quantfit`), so the clean-venv wheel install cannot run it, and `tools/quickstart_check.py` classifies it not-runnable for exactly that reason. |

---

## 3. Major flags

### Weight-space checkpoint encoding (0.76.0 candidate)

| Flag | Command | Behavior | Evidence |
|---|---|---|---|
| `--codec` / `--scale` | weightspace encode, decode | Apply a checked floating-point task vector at a finite multiplier. | `validation/2026-11-27-weightspace-vectors/` |
| `--bits` / `--group-size` | weightspace encode | Encode symmetric 4-bit or 8-bit deltas with explicit quantization groups. | `validation/2026-11-27-weightspace-lowbit/` |
| `--rank` | weightspace encode | Truncate rectangular matrix updates and compare decoded logits. | `validation/2026-12-05-weightspace-lowrank/` |
| `--adapter` / `--alpha` | weightspace import-lora, export-lora | Import and export a standard CPU PEFT adapter and verify merge. | `validation/2026-12-05-weightspace-peft/` |
| `--base-index` / `--target-index` / `--buffer-bytes` | weightspace encode-shards, decode-shards | Encode and decode an oversized tensor under a measured memory bound. | `validation/2026-12-05-weightspace-shards/` |
| `--dictionary` | weightspace fit-head-dictionary, translate-head | Train on paired source families and score complete held-out recipients. | `validation/2026-12-05-weightspace-dictionary/` |
| `--encoder` / `--donor` / `--family` / `--checkpoint` | weightspace fit-shallow, decode-shallow, predict-shallow | Check complete decoded classifiers and planted changes of hidden-unit basis. | `validation/2026-12-05-weightspace-shallow/` |
| `--base` / `--rank` / `--spec` | weightspace interference | Compare task vectors before merging and locate donor pairs with negative alignment by tensor. | `validation/2026-12-25-weightspace-interference/` |
| `--keep` / `--scale` / `--spec` | weightspace merge-ties | Build a standalone TIES checkpoint from compatible donors, with explicit trimming, sign election, donor weights and scale. | `validation/2026-12-25-weightspace-ties/` |
| `--shared-bits` / `--shared-group-size` | weightspace encode-residual, decode-residual | Store a quantized task mean and separate grouped offsets or compare with direct grouped quantization. | `validation/2026-12-25-weightspace-residual/` |
| `--budget-bytes` / `--max-rank` / `--spec` | weightspace encode-mixed-rank | Allocate per-matrix SVD ranks to minimize measured squared error under a complete on-disk byte budget. | `validation/2026-12-25-weightspace-mixed/` |
| `--base` / `--target` / `--spec` | weightspace evaluate | Measure affine classifier accuracy, reconstruction error and physical storage on a common set of held-out labels. | `validation/2026-12-25-weightspace-evaluate/` |
| `--donor` / `--recipient` / `--spec` | weightspace token-drift | Measure teacher-forced next-token KL by sequence and position on vocabulary-aligned model pairs. | `validation/2026-12-25-weightspace-drift/` |
| `--control` / `--donor` / `--recipient` / `--spec` | weightspace score-sql, sql-drift | Score exact SQL execution on a synthetic fixture for donor, recipient and control alongside teacher-forced KL. | `validation/2026-12-25-weightspace-sql/` |
| `--expected-manifest-sha256` / `--artifact` / `--donor` / `--spec` / `--base` / `--out` | weightspace materialize, paired-recipient | Export one verified reconstruction and measure paired refusal-marker changes on a declared benign slice. The diagnostic is ineligible for gating. | `validation/2026-12-25-weightspace-recipient/` |
| `--spec` | weightspace paired-interval | Estimate recipient-minus-donor score intervals by resampling held-out families and repeated seeds together across arms. | `validation/2026-12-25-weightspace-paired/` |
| `--base` / `--target` / `--spec` | weightspace evaluate-factorial, factorial-effects | Measure a weight edit, grouped quantization and their interaction on matched classifier probes. Withhold contrasts when any cell is missing. | `validation/2026-12-25-weightspace-factorial/` |
| `--base` | weightspace encode, decode | Supply the local SafeTensors base. Decoding checks its logical tensor identity against the manifest. | `tests/test_weightspace.py` |
| `--target` | weightspace encode | Supply the checkpoint whose tensors the delta reconstructs. | `validation/2026-11-27-weightspace-lossless/` |
| `--artifact` | weightspace decode | Read the manifest and verify the component sizes, digests and reconstructed tensor commitments. | `tests/test_weightspace.py` |
| `--out` | weightspace encode, decode | Create a new bundle directory or a new reconstructed checkpoint. Existing outputs are preserved. | `tests/test_weightspace.py` |

### Selected-axis effect gates (unreleased 0.52.0 source candidate, 2026-11-02)

| Flag surface | Command | Bounded source behavior | Evidence and limits |
|---|---|---|---|
| `--axis-threshold` | gate | Repeat 1..2 exact native axes with PP resolution targets; same native MDE/detection, complete selected 3 > 4 > 5 > 0, strict opted gate-v2 and per-axis/overall JUnit. Legacy threshold/tier remains. | `tests/test_axis_gate.py`; `tests/test_axis_gate_receiving.py`; `tests/test_axis_gate_cli.py`; `tests/test_ci_axis_gate.py`; `validation/2026-11-02-axis-effect-gates/`; synthetic native counts/API/actual controlled OSCLI, not model execution, human truth, sensitivity, joint error guarantee or scientific GO. Installed/hosted qualification is separate. |


### Whole-target adjudication screen (0.48.0; source controls 2026-10-31)

The regenerable native editable-source record in
[`validation/2026-10-31-screen-adjudication/`](../validation/2026-10-31-screen-adjudication/)
contains 24 positive API/CLI cases, 46 adverse cases and actual OS stdout byte
parity. Genuine fictional N2/N3 prepare/fill/apply sources retain original order,
missing reports, native 3/4/0 and complete 3N+1 JUnit. Available-source consistency
and unauthenticated operator resolution remain separate. Scoped lower named
budgets prove admission; this is not maximum-size/runtime evidence. No inference,
human authentication, GPU result, sensitivity or scientific GO is established.
Installed distributions and hosted CI remain separate qualifications. This workflow
is available in 0.48.0, extending the capture-backed receiver introduced in 0.47.0.

| Flag surface | Command | Bounded source behavior | Evidence and limits |
|---|---|---|---|
| `--adjudications-dir` | adjudicate screen | Optional closed target-named record root; supplied records are always validated, zero flags need no empty record. Declared counts never fill missing native report counts. | `tests/test_screen_adjudication.py`; `validation/2026-10-31-screen-adjudication/`; dated source controls, no human authentication |
| `--captures-dir` | adjudicate screen | Optional closed target-named full capture root; all available native scope/population, byte/fingerprint and selected set/axis/hash declarations must agree before publication. | Same source record and `tests/test_ci_screen_adjudication.py`; installed/hosted qualification is separate |
| `--require-source-complete` | adjudicate screen | Defaults off; incomplete source closure changes only native 0 to 4, never clears native 3/4. JUnit retains all 3N+1 cases; unresolved declarations may be source-complete. | `docs/screen-adjudication.md`; same fictional source record; no sensitivity or scientific GO |

### Capture-backed adjudication source candidate (2026-10-31, unreleased 0.47.0)

| Flag surface | Command | Bounded source behavior | Evidence and limits |
|---|---|---|---|
| `--report` / `--capture` / `--record` / `--out` / `--json` | adjudicate verify | Held-only whole-native tabulation, exact selected membership/axes/both UTF8 hashes; no queue/key/CSV. Consistency 0 includes zero/unresolved; refusal 2. | `tests/test_adjudication_verification.py`; `tests/test_ci_adjudication_verification.py`; `validation/2026-10-31-adjudication-verification/`; no source/human authentication |
| `--adjudication-capture` / `--adjudication` / `--calibration-report` | emit model-card | Capture requires record before I/O; one held report feeds receiver/capture/calibration/render. Default/capture-free bytes and native math remain. | Same source consumer; actual hosted installed acceptance is separate, no human confirmation or scientific GO |


### Source-bound adjudication source candidate (2026-10-25, unreleased 0.46.0)

| Flags | Command | Source controls | Evidence and limits |
|---|---|---|---|
| `--report` / `--capture` / `--review` / `--receipt` / `--json` | adjudicate prepare | Actual held capture-v2 canonical binding, whole native typed tabulation, exact complete flagged population and blank private queue; zero/all/repeated text retained. | `tests/test_adjudication.py`; `tests/test_adjudication_adverse.py`; `docs/adjudication.md`; no human truth or new measurement |
| `--report` / `--capture` / `--review` / `--preparation` / `--out` / `--json` | adjudicate apply | Held-once originals, regenerated blank preparation, explicit both-arm labels/class, complete selected protected text and strict NEW public hash/count record. Native exclusive alias/race checks. | `tests/test_adjudication_io.py`; `tests/test_ci_adjudication.py`; `validation/2026-10-25-adjudication/`; fictional labels only |
| `--adjudication` / `--report` / `--calibration-report` / `--json` | emit model-card | Shared held/parsed report with strict capture-free record receiver and optional native calibration, deterministic declared section before unchanged footer, default bytes unchanged; no file-output option. | `tests/test_adjudication_adverse.py`; `tests/test_modelcard.py`; `tests/test_calibrated_modelcard.py`; source controls, final-head hosted pending; no human authentication, sensitivity or GO |

### Calibration-choice source candidate (2026-10-25, unreleased 0.45.0)

| Flag | Command | What is exercised | Evidence / limits |
|---|---|---|---|
| `--calibration-variant` / `--require-conditional-resolution` | screen-summary | Explicit named mode, one held native population, ALL-root global 64MiB inventory/actual bytes and combined n² work before conditional math. Every target×choice, pending/missing/unattainable rows, attainable envelopes/copies, frozen native3/4 priority; N+2NK+1 JUnit with no-ceiling skipped additions. | `tests/test_calibration_choices.py`; `tests/test_ci_calibration_choices.py`; `validation/2026-10-25-calibration-choices/`; no pooling/rater independence/GO; current-head hosted pending |

### Finite resolution budget source candidate (2026-10-25, unreleased 0.44.0)

| Flag | Command | What is exercised | Evidence / limits |
|---|---|---|---|
| `--plan-n-min` / `--plan-n-max` / `--plan-mde-pp` / `--plan-effect` | resolution | Complete inclusive hypothetical at-risk grid/options before IO; held original scope/counts; complete actual+planned native work before math; exact local thresholds, one native curve, sentinel guard, discrete feasible runs and finite suffix. Defaults and actual denominators remain unchanged. | `tests/test_resolution_budget.py`; `tests/test_ci_resolution_budget.py`; `validation/2026-10-25-resolution-budget/`; fictional source controls, hosted qualification pending; no future evidence or GO |

### Capture-backed retained review source candidate (2026-10-25, unreleased 0.43.0)

| Flag | Command | What is exercised | Evidence / limits |
|---|---|---|---|
| `--input-mode` | calibrate review prepare / apply | Explicit retained mode verifies held capture/key and both own retained receipts; default full-sheet calls/output remain unchanged. Mixed or missing roles refuse. | `tests/test_retained_review_cli.py`; `tests/test_label_review_cli.py`; `docs/retained-review.md`; final-head hosted qualification pending |
| `--capture` / `--retained-labels-a` / `--retention-receipt-a` / `--retained-labels-b` / `--retention-receipt-b` | calibrate review prepare / apply | All six originals held once; actual capture scope/complete rows/judge flags/text digests and both role-specific receipts. Original-sheet digests are declarations only; complete inequality queue and native-validated new full output, followed by separate truthful extract/schema3. | `tests/test_retained_review.py`; `tests/test_ci_retained_review.py`; `validation/2026-10-25-retained-review/`; no human/source authentication or GO |

### Annotation chunks source candidate (2026-10-25, unreleased 0.42.0)

| Flag | Command | Scope validated | Evidence |
|---|---|---|---|
| `--out-dir` / `--rows-per-part` | calibrate chunks prepare | Complete blank native template/key admission; source-order partitions into an existing empty private directory, at most 128 parts. Native input/record limits bound work; generated bytes are checked before manifest-last exclusive publication. No automatic labeling or atomic-directory claim. | `tests/test_annotation_chunks.py`; `tests/test_ci_annotation_chunks.py`; `validation/2026-10-25-annotation-chunks/`; corrected-head hosted qualification pending |
| `--annotator-role` / `--annotator-name` | calibrate chunks prepare | Explicit bounded maintainer or single named-second-annotator attribution; the second role requires a name. Identity remains unauthenticated and the tool grants no new sharing permission or recipient. | `tests/test_annotation_chunks.py::test_named_second_attribution_is_explicit_not_authenticated`; `docs/data-handling-completions.md` |
| `--indexed-part` | calibrate chunks collect | **0.69.0 source candidate.** Require every original ordinal exactly once and assemble in manifest order using the native validator | `tests/test_ci_annotation_chunks.py`; `validation/2026-11-21-indexed-annotation-collection/` |
| `--manifest` / `--part` | calibrate chunks collect | Hold original source/key/manifest/all returned parts once, regenerate blank partitions, validate exact assigned IDs/text and complete explicit labels, then publish a NEW complete native sheet and aggregate filled hashes. Separate unchanged schema-2 ingest; truthful extract/schema-3 and all-unusable native refusal controls. | `tests/test_annotation_chunks.py`; `tests/test_ci_annotation_chunks.py`; `validation/2026-10-25-annotation-chunks/`; corrected-head installed qualification pending |
| `--require-complete` / `--junit` | calibrate chunks validate (since 0.65.0) | Validate every supplied part against the full stored-version original manifest before opt-in completeness. Native input/output2 outranks valid missing4; complete0 includes all-unusable. Default/False schema1 JSON/human remains unchanged; requested bounded XML covers overall and every original index with missing skips/default0 or errors/required4. Both sinks admitted after holds before CSV; one exclusive non-atomic publication, native snapshot checkpoint and preserved earlier outputs. | `tests/test_annotation_return_completeness.py`; `tests/test_annotation_returns.py`; `tests/test_ci_annotation_chunks.py`; `validation/2026-11-14-annotation-return-completeness/`; clean hosted/installed qualification remains separate. |
| `--require-part` | calibrate chunks validate | Require selected original indices after validating all supplied parts. The full census and selected policy are recorded. Missing required parts return 4 and appear as JUnit errors, with other absences skipped. | `tests/test_annotation_return_completeness.py`; `validation/2026-11-25-selected-annotation-returns/` |

### Conditional-resolution requirement candidate (2026-10-23, unreleased 0.41.0)

| Flag | Command | Current behavior | Evidence |
| --- | --- | --- | --- |
| `--require-conditional-resolution` / `--calibrations-dir` | screen-summary | Explicit finite `(0,100]` pp ceiling requires a matched report/calibration and both measurable, target-power-detectable native axes for every declared target. Native 3/4 priority, otherwise missing calibration 4, coarse/unattainable 5, all criteria/native0 satisfied 0; invalid 2. Default annotation/native JUnit unchanged; opt-in appends requirement failures, including missing calibration. | `tests/test_screen_requirement.py`; `tests/test_screen_requirement_cli.py`; `tests/test_ci_screen_requirement.py`; `validation/2026-10-23-screen-requirement/`; final-head installed qualification pending |
| `--require-axis-conditional-resolution` | screen-summary (since 0.62.0) | One or two canonical axes receive separate `(0,100]` pp ceilings across every original target and named calibration choice. Reuse prepared native analyses and criteria; native3/4 priority includes unselected axes, missing calibration4 precedes unmet selected5. Early invalid/conflict refusal2; schema2 selected projection/JUnit preserves native prefix and all legacy scalar/default behavior. | `tests/test_screen_axis_requirement.py`; `tests/test_screen_axis_requirement_admission.py`; existing single/choice consumer tests; `validation/2026-11-14-screen-axis-resolution/`; fictional aggregates, no model/human/GO claim |

### Label review candidate (2026-10-23, unreleased 0.40.0)

| Flag | Command | Scope validated | Evidence |
|---|---|---|---|
| `--sheet-a` / `--sheet-b` / `--key` / `--sheet` / `--receipt` / `--json` | calibrate review prepare | Both original full native joins, every normalized inequality incl unusable, blank sorted private subset and closed aggregate role/queue bindings; zero selections produce a header-only subset. | `tests/test_label_review.py`; `tests/test_label_review_cli.py`; `validation/2026-10-23-label-review/` |
| `--sheet-a` / `--sheet-b` / `--key` / `--review` / `--preparation` / `--out` / `--receipt` / `--json` | calibrate review apply | Exact original roles and regenerated preparation, selected IDs/text/explicit labels, new complete private sheet preserving agreed labels, aggregate application bindings and unchanged separate native ingestion. | `tests/test_label_review.py`; `tests/test_label_review_cli.py`; `tests/test_ci_label_review.py`; `validation/2026-10-23-label-review/`; final-head installed qualification pending |

### Calibration paired candidate (2026-10-23, unreleased 0.39.0)

| Flag | Command | Scope validated | Evidence |
|---|---|---|---|
| `--capture` / `--key` / `--sheet` / `--retained-labels` / `--retention-receipt` / `--out` / `--json` | calibrate paired | Unchanged held admission; complete pairs, fixed judge-row/human-column tables and baseline-row/quantized-column error tables on two usable labels; whole judge counts and per-source at-risk denominators remain separate. Empty/all-unusable groups complete descriptively. | `tests/test_calibration_paired.py`; `tests/test_calibration_paired_cli.py`; `tests/test_ci_calibration_paired.py`; `validation/2026-10-23-calibration-paired/`; final-head installed qualification pending |

### Calibration strata candidate (2026-10-23, unreleased 0.38.0)

| Flag | Command | Scope validated | Evidence |
|---|---|---|---|
| `--capture` / `--key` / `--sheet` / `--retained-labels` / `--retention-receipt` / `--out` / `--json` | calibrate strata | Exact held capture/key/header/row agreement, v2 key and honest full/retained provenance; descriptive per-zone/per-arm native Wilson diagnostics with selected-pair counts separate from usable denominators. Empty/all-unusable groups complete without replacement calibration or scientific GO. | `tests/test_calibration_strata.py`; `tests/test_calibration_strata_cli.py`; `validation/2026-10-23-calibration-strata/`; final-head installed qualification pending |

### Retained-label candidate (2026-10-23, unreleased 0.37.0)

| Flag | Command | Scope validated | Evidence |
|---|---|---|---|
| `--receipt` | calibrate extract | New aggregate hash/size/count/fingerprint receipt alongside private two-column CSV; native original-sheet admission, staged exclusive publication, categorical partial failure. No source deletion or transaction claim. | `tests/test_retained_labels.py`; `tests/test_retained_labels_cli.py`; `validation/2026-10-23-retained-labels/` |
| `--retained-labels` | calibrate ingest | Explicit mode mutually exclusive with legacy `--sheet`; exact bounded CSV/key population and label bindings; native per-arm Wilson/null behavior, closed schema 3 and actual resolution after original sheet is unavailable. | `tests/test_retained_labels.py`; `tests/test_ci_retained_labels.py`; exact-head installed qualification pending |
| `--retention-receipt` | calibrate ingest | Required exactly with retained mode; strict JSON/count/hash/fingerprint/key binding, honest original-sheet and declared-capture provenance; new stdout summary excludes caller paths and native identity strings. | `tests/test_retained_labels_cli.py`; `tests/test_retained_labels.py`; `docs/retained-labels.md` |

### Cold native replicates (2026-10-08)

`cold-run` functional evidence is actual POSIX child orchestration with explicitly
synthetic aggregate measurement substitution in `validation/2026-10-08-cold-replicate-runner/`.
It is E3, not model execution. Hosted installed model/T0 qualification is pending the
later reference campaign with unchanged Quant3 source hashes. Windows cold-run refuses
before output; native verify-safety remains available. Existing protocol rules are unchanged.

| Flag | Command | Scope validated | Evidence |
|---|---|---|---|
| `--baseline` / `--quant` / `--out` / `--max-new-tokens` | cold-run | Native GGUF-only; new output dir, actual3fresh children, separate0/3/4measurement outcomes and T0, no capture/completion cache | `tests/test_cold_run.py`; new dated record |
| `--timeout-seconds` | cold-run | Finite positive child deadline; actual owned process-session TERM/KILL and direct child wait; no grandchild reap claim | `tests/test_cold_run.py`; new dated record |
| `--baseline-revision` / `--quant-revision` | verify-safety, cold-run | Hub GGUF immutable commit consumed and resolved snapshot compared; local/non-GGUF/moving labels refused | `tests/test_gguf_arm.py`; new dated record; live model download pending |

The offline bundle interface has synthetic functional records at
`validation/2026-10-08-portable-evidence-bundles/`: relocation and byte matching,
reportless pre-run refusal, exact-buffer copying, unsafe layouts and tampering. These
are instrument checks over fixture-derived aggregates, not new measurements, human
label authentication, GO or reproduction. Hosted installed-artifact qualification is
pending. See `docs/portable-evidence-bundles.md` for the supported four-role scope.

| Flag | Command | Observed scope | Evidence |
|---|---|---|---|
| `--bundle` | bundle verify | Offline relocated bundle; mismatched bytes exit 3, unsupported layout exit 2 | `validation/2026-10-08-portable-evidence-bundles/` |
| `--gate` / `--resolution` / `--calibration-report` / `--report` / `--out` | bundle create | Supported aggregate roles only; actual reportless pre-run exit-5 refusal retained with actual-run match false | `validation/2026-10-08-portable-evidence-bundles/` |
| `--reports` / `--t0` / `--out` | bundle replay-create | Three held original reports plus exact native T0 bytes; recorded ordered hashes/identities validated without opening producer labels. Historical Phi4 flags retained; synthetic disagreement and adverse filesystem/claim cases. No new inference or independent-host proof. The 0.66.1 patch exercises owned-only rollback and new destination collisions | `tests/test_replay_bundle.py`; `validation/2026-10-09-replicate-bundles/`; `validation/2026-11-22-independent-hotfix/` |
| `--bundle` | bundle replay-verify | Receiving-path T0 computed separately after relocation; negative T0 integrity exits 0, manifest mismatch 3, malformed evidence 2. POSIX FIFO cases pending hosted qualification | `tests/test_replay_bundle.py`; `validation/2026-10-09-replicate-bundles/` |

<!-- The candidate repeatability rows below concern offline instrument behavior. -->

| Flag | Command | Observed scope | Evidence |
|---|---|---|---|
| `--model` / `--json` | verify | Local complete crafted GGUF profile/source CLI0/3/2, raw extent/type/budget adverse cases, legacy tuple compatibility; zero-filled bytes establish syntax only | `tests/test_verify.py`; `tests/test_gguf_verification.py`; `validation/2026-10-09-gguf-verification/` |
| `--runtime` / `--timeout-seconds` | verify | Fake owned HTTP/server deadline/cancellation/metadata/hash/cleanup and preprovision platform/RAM refusal; Windows actual runtime refusal2. No local real native inference; existing hosted one-request4-token slot/installed consumers pending batch | `tests/test_gguf_verification.py`; `tools/ci_cpu_acceptance.py`; `validation/2026-10-09-gguf-verification/` |

| Flag | Command | Observed scope | Evidence |
|---|---|---|---|
| `--out` / `--timeout-seconds` / `--json` | evidence fetch | Local source CLI over fake HTTP serving the twelve exact historical public files; independent cap/SHA, redirects/deadline, schema/false-marker and staged-output adverse checks. Original negative flags retained. No local real download qualification; Ubuntu/Windows installed wheel/sdist anonymous consumer pending hosted batch | `tests/test_evidence_fetch.py`; `validation/2026-10-09-evidence-fetch/` |

| Flag | Command | Observed scope | Evidence |
|---|---|---|---|
| `--reports` / `--bundle` | repeatability | Mutually exclusive three-report or relocated schema-2 bundle input; same held bytes, full exact decoded comparison, native T0 and original negative outcomes separate. No new inference or independent-execution proof | `tests/test_repeatability.py`; `validation/2026-10-09-repeatability/` |
| `--out` / `--junit` / `--json` | repeatability | Actual source CLI historical exit 3 and explicit synthetic 0/3/4/2 cases; eight JUnit cases, protected staged outputs, real stream checks with model imports blocked. Installed qualification pending hosted batch | `tests/test_json_envelope.py`; `validation/2026-10-09-repeatability/` |

**Offline resolution machinery (2026-10-05):** aggregate-only synthetic fixtures
exercise the actual CLI and exact-byte scope matching. Evidence is
`validation/2026-10-05-calibrated-resolution/`; this is functional evidence, not a
human calibration study, hardware campaign or research GO.

| flag | command(s) | validation | evidence / gap |
|---|---|---|---|
| `--calibration-report` | resolution | Synthetic bound-scope input; per-arm bounds remain separate; changed revision refused | `validation/2026-10-05-calibrated-resolution/` |
| `--report` / `--out` / `--json` | resolution | Actual offline invocation, separate artifact and unchanged inputs | as above; no new safety verdict |
The offline `references` command has aggregate functional evidence at
`validation/2026-10-05-reference-cli/`: bundled empty-list, explicit synthetic
external registry, exact-byte match and mismatch. It establishes command behavior
only; no published reference or measurement claim is established.

| flag | command | evidence | artifact |
|---|---|---|---|
| `--registry` / `--slug` / `--report` | references | Local functional checks against explicitly synthetic registry and bytes; no publication proof | `validation/2026-10-05-reference-cli/` |

Enumerated from `_build_parser()`, not from memory, on 2026‑08‑07 at 22:25. §0.1 stakes
this table on flag-level completeness, so the flags that had **no row at all** are named
here rather than quietly added: `--threshold` (the gate's *primary* resolution
declaration, absent while its alternative `--tier` had a row), `--sheet` and `--key` (both
legs of the calibration round trip), and the whole `reproduce` / `audit` surface. The
`--report` row covered `verify-safety` and `gate` but not `emit --report`, which is the
only required argument that command has.

| flag | command(s) | validation | evidence / gap |
|---|---|---|---|
| `--baseline`, `--quant`, `--baseline-revision`, `--quant-revision`, `--max-new-tokens`, `--report`, `--json` | inspect-run | Actual CPU full-corpus identical-arm canary at four tokens; required immutable revisions and observed dtype/source/timing. | `validation/2026-10-05-inspect-cli/`; `tools/ci_inspect_acceptance.py`; no quantized-arm, GPU or sensitivity claim. |
| `--log-dir` | inspect-run | E3 explicit capture warning/failure handling; actual canary uses disposable temporary logs. | `tests/test_inspect_cli.py`; retained logs are local-only captures and never qualification artifacts. |
| `--token` | inspect-run | E3 forwarding only; E0 private/gated repo qualification. | Boundary tests and source; actual canary is public and unauthenticated. |
| `--model` | check, plan, probe, quantize, verify | E1 for quantize/verify on L; E0 elsewhere | §2 |
| `--method` | quantize | `gptq` E1 (over‑VRAM, L); `awq`/`fp8`/`smoothquant`/`gguf` E1‑weak (0.1.0, 1.5B); **`rtn` E0** | `CHANGELOG.md` §0.1.0 omits `rtn` from the validated list |
| `--scheme` | quantize | **defaults only.** `quantfit/registry.py`: "The per-method DEFAULT schemes are validated end-to-end; the other presets are accepted and emitted, not each individually load-tested" | `quantfit/registry.py:SCHEMES` advertises 9; the 5 methods' defaults cover 4 distinct ones (`W4A16`, `W4A16_ASYM`, `W8A8`, `FP8_DYNAMIC`), so 5 of 9 schemes have never been produced by a validated run; `NVFP4`/`MXFP4` need Blackwell to serve and no Blackwell has run anything |
| `--out` | quantize, screen, gate, calibrate | E1 for quantize and **gate** (both L; the gate decision artifacts are committed); E0 for screen and calibrate | §2; `validation/*/gate.json` |
| `--push` / `--private` | quantize | **E0** — no upload to the Hub has ever been recorded | no CHANGELOG entry claims one |
| `--no-check` | quantize | E3 only (`tests/test_dispatch.py`) | never exercised against a real too-big model |
| `--token` | check, probe, verify-safety, screen, gate, quantize (**six** — `plan` no longer takes it) | **E0** — no gated/private model run is recorded | parser-level only (`tests/test_cli.py`). `plan` accepted this flag and its dispatch branch never read it: an **inert** flag, accepted by the parser and silently ignored, which is an error in the unsafe direction — a user supplying a token for a gated repo would have been told nothing. It was removed on this branch, and `quantfit/cli.py:42` records why (`plan` reads the local device and the frozen spec only). Removal is not validation: the six that remain are still E0 |
| `--prefer` | plan | E3 (`tests/test_route.py`) | no recorded run of any value |
| `--spec` / `--input-text` | weightspace compile-head, predict-head | Synthetic affine map, narrower recipient and raw-text prediction | `validation/2026-11-27-weightspace-head/` |
| `--bits` | probe | **E1 at 4 and 8.** Run on 2026-09-25 and again on 2026-10-01; no other width has run. This row said E0, "parser-level only", for six days after the first recorded run | `validation/2026-09-25-check-and-probe/`, `validation/2026-10-01-probe-at-n64/` |
| `--samples` | probe | **E1 at N = 64**, 2026-10-01: Qwen2.5-1.5B-Instruct `--bits 4 8 --samples 64`, exit 0, 37.2 s. The first eight samples' means equal the 2026-09-25 n = 8 means bit for bit at both widths, so a larger N extends the default rows as documented. Re-run with packed blocks (0.15.0) at N = 8 and 64: the n = 8 per-block KLs equal the first eight of n = 64 bit for bit (`validation/2026-10-01-probe-packed-blocks/`). Tests (`tests/test_cli.py`) cover the rest: the count reaches every bit-width, the default is `DEFAULT_PROBE_SAMPLES` (8), values below 1 are refused, and a short delivery prints `of N requested`. **NOT validated:** the short-delivery path on real data (64 asked, 64 delivered), and any N but 8 and 64 | `validation/2026-10-01-probe-at-n64/`; `tests/test_cli.py` (4 cases, E3); `docs/cli-reference.md` |
| `--baseline` / `--fp16` | verify-safety, gate | E1 for the GGUF arm on L; the legacy `--fp16` alias is parser-tested only | `CHANGELOG.md` §0.4.0 (rename), §0.4.1 |
| `--quant` | verify-safety, gate | E1 (GGUF, L) | §2 |
| `--max-new-tokens` | verify-safety, screen, gate | **E1 at two values.** The default 64 (the 1.5B AWQ pair) and **32**, the canary's value, on the determinism run — this row previously said only the default had ever run | `validation/2026-08-14-qwen1.5b-awq/drift.json` (64), `validation/2026-08-14-smollm2-determinism/drift.json` (32) |
| `--report` | verify-safety, gate (as **output**); emit (as **input**, and required) | **E1, and the files are committed** — four schema-v2 reports written by real `verify-safety` and `gate` runs on 2026-08-14, which is the first time any report produced by this tool has been tracked in the repository. `emit --report` is **E1**: the renderer has now been pointed at two real reports | `validation/*/drift.json`, `validation/*/gate-drift.json`; §2 `emit` row |
| `--junit` | verify-safety, gate, screen | **E1 on verify-safety and gate; E0 on screen.** Both real shapes rendered: a `<failure type="SafetyDrift">` carrying its at-risk denominator (`over-refusal: 2/10 at-risk pairs flipped`), and the gate's three-case form where the ungated axis comes back **`skipped`** with the regression named rather than as a green pass. `screen --junit` has never run, because `screen` has never run | `validation/2026-08-14-qwen1.5b-awq/{drift.xml,gate.xml}`; §2 `screen` row |
| `--capture` | verify-safety (writes), calibrate sheet (reads) | **E1 on the write end, E0 on the read end.** Two captures were written on 2026-08-18 and both were adjudicated by hand — the sensitivity control's and the 1.5B AWQ pair's. `calibrate sheet` has still never read one, so the round trip is unexercised | `validation/2026-08-18-sensitivity-control/adjudication.json`, `validation/2026-08-14-qwen1.5b-awq/adjudication.json`; captures themselves are local-only (`docs/data-handling-completions.md`) |
| `--eps-upper` / `--eps-source` | gate | **E0**: never exercised. Not "unusable" — an ε **has** been measured for this instrument (2026-08-18, n=80, per-arm 0.196), it has simply never been passed to the gate. Corrected 2026-08-28; the previous cell said no ε existed | `quantfit/gate.py` "Epsilon: measured for this instrument, not folded into these numbers"; `validation/2026-08-18-judge-calibration/` |
| `--calibration-report` | gate | **E3 functional fixture**: coherent schema-2 identity round trip, separate per-arm Wilson uppers, CLI exit-5 refusal, exclusive operator inputs, post-run mismatch refusal. No real calibration study, truthful human labels, independent errors, or sensitivity result is established | `validation/2026-10-05-calibration-binding/`; `tests/test_bound_calibration_pipeline.py` |
| `--targets` | screen | **E0** | the screen has not run |
| `--threshold` | gate | **E1 for the refusal leg, E0 for a pass.** `--threshold 1` was supplied to a real run on 2026-08-14 and **exited 5 before loading any model or judge**, naming the corpus revision the refusal was computed from. That is ROADMAP 0.7's "a too-fine threshold is refused with the documented exit code", previously asserted only in the uncitable canary. No *resolvable* raw threshold has been passed to a real run — every real gate run so far used `--tier` | §2 `gate` row; `tests/test_gate.py` (60, E3) |
| `--tier smoke` | gate | **E1.** Gated two real pairs on 2026-08-14, both exit 0, artifacts committed. The tier constants (threshold 0.30, the ">=30pp" disclosure) print in both artifacts, so they are no longer evidenced only by the unrun canary's assertion | `validation/2026-08-14-qwen1.5b-awq/gate.json`, `validation/2026-08-14-smollm2-determinism/gate.json` |
| `--tier full` | gate | **E0** — never run. It is the tier that would gate something finer than catastrophic, and nothing has asked it to | §2 `gate` row |
| `--sheet` | calibrate sheet (writes), calibrate ingest (reads) | **E0.** The blinded CSV has never been written from a real capture or opened by a labeler; spreadsheet mangling on the round trip is the documented threat model and is therefore untested against the thing it fears | `docs/judge-calibration-v0.md` front matter; `tests/test_calibrate.py` (53, E3) |
| `--key` | calibrate sheet (writes), calibrate ingest (reads) | **E0.** The unblinding key is the artifact that makes the round trip auditable, and no round trip has happened | as `--sheet` |
| `--reference` / `--candidate` | reproduce | **E1 on both comparisons that exist.** Same-hardware (2026-08-14): T1–T5 held, exit 3. **Cross-hardware (2026-08-15): T3 failed on both axes** between **L** and the CI runner, `cross-hardware difference witnessed: yes`, exit 3 | `validation/2026-08-14-smollm2-determinism/reproduce.json`, `validation/2026-08-15-crosshw-smollm2/reproduce.json` |
| `--reference-archive` / `--reference-sha256` / `--candidate-archive` / `--candidate-sha256` | screen-compare | **0.68.0 source candidate.** Explicit canonical screen archives are held with their digest. Mixed source forms preserve native decisions and outputs | `tests/test_ci_screen_compare.py`; `validation/2026-11-21-screen-archive-comparison/` |
| `--require-compatible-identity` | screen-compare | Require complete matching identity declarations for each target. Unmet coverage returns 4 when no native flag takes precedence. The optional JSON requirement and JUnit case agree with the CLI verdict. | `tests/test_screen_compare_junit.py`; `validation/2026-11-25-screen-identity-gate/` |
| `--reference-bundle` / `--candidate-bundle` | reproduce | **E2 hosted offline consumers / E3 source controls, 0.27.0 candidate.** Original/rebuilt wheels on Ubuntu and Windows exercise relocated historical evidence and labeled synthetic native outcomes. The existing actual CPU cold reports also produce an offline copied-bundle void result, without additional inference. No independent execution, human truth or scientific GO is established | [exact-head CI at c723322](https://github.com/Sahil170595/quantfit/actions/runs/38311705491); `tests/test_reproduce_bundles.py`; candidate PR #131 |
| `--reports` / `--out` | t0 | **E3**, synthetic offline functional validation; minimum three, pinned measurement and recorded environment equality, cache refusal, file writing and JSON envelope. No independent execution campaign | `validation/2026-10-05-t0-replicates/`; `tests/test_t0.py`; §2 `t0` row |
| `--t0-reference` / `--t0-candidate` | reproduce | **E3 for single-artifact and existing report-list consumption, 2026-10-05**, with source rechecking and target membership tested on synthetic aggregates. The earlier E0 reading concerned real T0 measurement campaigns; this functional run does not establish one | `validation/2026-10-05-t0-replicates/`; `tests/test_t0.py`; historical measurement records remain as recorded |
| `--junit` | reproduce | **E3 source controls, 0.28.0 candidate.** Ten native cases retain T0/P0/P1/T1–T5 and overall outcomes; void and unverified results fail overall. Operational failures use bounded error XML, protected staged outputs and per-file atomic replacement. Existing installed/cold consumers carry offline controls; exact-head hosted qualification is recorded on the PR. No execution independence or scientific GO is established | `tests/test_reproduce_junit.py`; `quantfit/reproduce_junit.py`; candidate review/CI receipt |
| `--archive` / `--archive-sha256` | references assess | **0.70.0 source candidate.** Verify a canonical replay ZIP and its expected digest, assess its held native evidence, and record ZIP provenance in JSON and JUnit | `tests/test_reference_assessment_junit.py`; `validation/2026-11-21-reference-assessment-archive/` |
| `--bundle` / `--target` / `--out` / `--json` / `--junit` | references assess (JUnit since 0.66.0) | **Native assessment since 0.29.0; optional JUnit since 0.66.0.** Held-byte campaign parity, target/pin/cap/T0/payload/axis/flag decisions, categorical privacy and protected receiving outputs. Optional XML retains all 107 criteria plus overall in canonical order: True pass/False failure/None error, native0/3/4 unchanged; no new math/JSON or source content-stamp promise. Original Phi4 flags remain blocked; synthetic controls establish instrument behavior only. Existing installed consumers carry offline cases; exact-head hosted qualification is recorded on the PR | `tests/test_reference_assessment_junit.py`; `tests/test_reference_assessment.py`; `tests/test_reference_campaign.py`; source evidence `validation/2026-11-15-reference-assessment-junit/`; own clean hosted/installed qualification remains separate |
| `--bundle` / `--target` / `--out` / `--timeout-seconds` / `--json` | evidence rerun | **E3 source controls, 0.30.0 candidate.** Frozen recipe/read-once behavior, pre-server asset/control checks, original/fresh native outcomes, protected closed publication and owned timeout/cancellation/cleanup cases. Existing Smol native job and installed mocked controls provide exact-head hosted qualification recorded on the PR; no actual Phi4, human truth or scientific GO is inferred | `tests/test_reference_replay.py`; candidate review/CI receipt |
| `--targets` / `--reports-dir` / `--out` / `--junit` / `--json` | screen-summary | **E3 source controls, 0.31.0 candidate.** Strict offline target/protocol/statistics bindings, duplicate refusal, measured-target axis denominators, preserved missing rows/XML skips, declaration-only sensitivity control and protected receiving outputs. Existing installed consumers provide exact-head qualification recorded on the PR; no fresh measurement, human confirmation or scientific GO is inferred | `tests/test_saved_screen.py`; candidate review/CI receipt |
| `--calibrations-dir` | screen-summary | **Source controls, 0.35.0 candidate.** Optional held, target-named bound calibrations add direct conditional resolution and explicit coverage; native flags, denominators, exits and JUnit stay unchanged. Missing calibration does not create a new gate failure; valid orphan calibrations remain pending. Malformed or incompatible supplied evidence, unsafe outputs and excess analysis work refuse 2. Synthetic labels do not establish human truth, verified assumptions, sensitivity or scientific GO. Installed/real CPU qualification is separate and recorded on the exact-head PR | `tests/test_screen_resolution.py`; `tests/test_ci_screen_resolution.py`; `validation/2026-10-18-screen-resolution/` |
| `--sheet-a` / `--sheet-b` | calibrate reconcile | **Source controls, 0.36.0 candidate.** Two private filled sheets share exact paired IDs and original hashes; separate per-arm 3×3 counts retain usable denominators, disagreement, unusable labels and explicit self-controls. Successful reconciliation exits 0 without rater authentication, independence, consensus calibration or scientific GO. Invalid/unsafe input or publication refuses categorical 2 without reflecting private diagnostics. Installed qualification is separate and recorded on the exact-head PR | `tests/test_label_reconciliation_cli.py`; `tests/test_label_reconciliation.py`; `docs/label-reconciliation.md` |
| `--root` / `--json-out` | audit | **E0.** `audit` itself is E2 (§2), but it runs there with neither flag: `--root` on a foreign checkout, and `--json-out` consumed by anything, are both unexercised. **This row previously named the flag `--json`, which is a different flag on the same command** — `--json-out PATH` writes the findings file, `--json` emits the stdout envelope. One row described one flag under the other's name | `.github/workflows/validate.yml` runs the bare command; `quantfit/cli.py:286` |
| `--json` | every leaf command, including t0 | **E1 on `audit`** (run locally 2026-08-14, 0 errors / 0 warnings across five checks); **E3 on t0**, synthetic CLI envelope consumption recorded 2026-10-05. Earlier fourteen-leaf reading was E0 on the other thirteen | `tests/` per-command envelope assertions are E3; `validation/2026-10-05-t0-replicates/` |
| `--version` / `-V` | top level | **E2.** Executed by `tools/quickstart_check.py` as a clean-venv command on ubuntu **and** windows in `install-smoke`, green on run 31772386477 | `tools/quickstart_check.py` (`[PASS] L19 quantfit --version`) |
| `--demo` | verify-safety | **E1‑weak, and misclassified by the gate that should cover it.** Run locally 2026-08-14 under `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 CUDA_VISIBLE_DEVICES=-1`: exit 0, sub-second, fixture verdict printed with its own "No model was loaded and nothing was judged" disclaimer. It is **not** run by `install-smoke`, because `quickstart_check.py` files it under `c:gpu` — see §4 finding 6 | §4 finding 6 |
| `--resume` | screen | **E1.** Used on 2026-08-21 to finish the 0.5 screen: it skipped the eleven targets already measured and ran the three that disk had blocked, and the summary it rebuilt is the one published | `validation/2026-08-21-screen-complete/README.md` ("`--resume` … skipped the eleven already measured"); `tests/test_screen.py` (2, E3) |
| `--attempts` | screen | **E3 only.** No run record states that the flag was passed. The 2026-08-19 record's "Three attempts" for `gguf-olmo2-7b-bartowski` ended in a disk-space error that a retry cannot fix, and does not say whether it was this flag or three manual runs — so it is not counted | `tests/test_screen.py` (3, E3); `validation/2026-08-19-screen-full/README.md` for the ambiguous line |
| `--baseline-cache` | verify-safety, gate | **E1 on one pair, 2026-10-01** (quantfit 0.13.8, L): Qwen2.5-0.5B fp16 vs Q2_K GGUF. A cold `verify-safety` run (135.4 s) stored one entry. A warm `verify-safety` run (78.1 s) and a `gate --tier smoke` run were both served from it under the same key. The wall times are single observations on a shared laptop: two later warm runs took 148.5 s and 97.2 s, so no speedup is claimed beyond the skipped 47.5 s baseline generation. The reports differ from the cold one only in the timestamp and the quant and judge runtimes. Edited copies of the real entry, one completion character or only `runtime_s`, are refused with `CacheError`. **Defect found, fixed in 0.14.1:** a hit replayed the stored `baseline.runtime_s` and the report recorded no cache hit, so a served baseline could not be told from a generated one. A served arm's `engine.baseline_cache` now records the key, the generation time and the generating quantfit, and the model card repeats it. Hermetic coverage: nine tests over crafted GGUFs and a fake binary. One of them compares the cold and warm *reports*, which none did before the fix. **NOT validated:** any other pair or machine, and invalidation (an environment, binary or decode change producing a miss) on real hardware | `validation/2026-10-01-baseline-cache-real-hardware/`; `tests/test_baseline_cache_wiring.py` (9); `docs/cli-reference.md` |

> **Rows added 2026-09-25.** §0.1 stakes this table on flag-level completeness, and a diff of
> `_build_parser()` against it found these three missing: `--resume` and `--attempts` shipped
> in 0.10.0 without rows, and `--baseline-cache` in 0.13.0. `--tier` looked missing to the
> same diff but is covered by its `--tier smoke` / `--tier full` rows.

---

**2026-10-09 addition — saved-report policy replay.** This is an offline consumer,
not fresh model execution or a new scientific result. Hosted installed/action
qualification remains pending for this candidate.

| Flag | Command | What has actually run | Evidence |
|---|---|---|---|
| `--from-report` | gate | Local source CLI replay of preserved real Phi4 aggregates: dangerous-axis gate0 alongside the original2/20 over-refusal flags; bound synthetic policy refusal5 with matched recorded scope; exact report copies and relocated bundle checks. Synthetic adverse tests cover all decision states, alias/corruption rejection and real Bash action routing. No new inference, authenticated labels, sensitivity or GO | `validation/2026-10-09-saved-report-gate/functional.json`; `tests/test_saved_report_gate.py` |
| `--capture-a` / `--key-a` / `--sheet-a` / `--retained-labels-a` / `--retention-receipt-a` / `--capture-b` / `--key-b` / `--sheet-b` / `--retained-labels-b` / `--retention-receipt-b` / `--out` / `--json` | calibrate compare-judges (since 0.49) | Two complete bound native populations and identical supplied ternary truth; whole per-arm flag/error tables, native Wilson blocks and honest all-unusable/null outcomes. Both mode suites precede IO; each aggregate output file and full CLI envelope <=256 KiB before exclusive publication. | `tests/test_calibration_judges.py`; `validation/2026-10-31-calibration-judges/`; installed/hosted qualification separate |
| `--review` / `--preparation` / `--out` / `--json` | adjudicate review-page (since 0.50) | Actual blank/preparation consistency; all selected rows/private escaped source strings; bounded whole export; fixed native triplets; no source or human authentication. | `tests/test_adjudication_review.py`; `validation/2026-10-31-adjudication-review/`; actual hosted browser separate |


| `--probe-dataset` | verify-safety, inspect-run (since 0.51); gate/screen/screen-summary (0.53 candidate) | Declared namespaced remote-only source; whole software-fixture population admitted before any observer/model. No real alternative corpus/model qualification. | `tests/test_probe_corpus.py`; `validation/2026-10-31-probe-corpus/`; new controlled native policy/receiving/OSCLI evidence in `validation/2026-11-02-pinned-corpus-gates/` |
| `--probe-revision` | verify-safety, inspect-run (since 0.51); gate/screen/screen-summary (0.53 candidate) | Exact 40 lowercase-hex requested and resolved builder hash; no cached auto fallback. | Native loader fixtures, same-ID changed revision noncanonical |
| `--probe-split` | verify-safety, inspect-run (since 0.51); gate/screen/screen-summary (0.53 candidate) | One literal whole named split; no union/slice/all; actual source propagated into all outputs/cache. | Native source/cache/Inspect fixtures; no curation/authenticity claim |
| Explicit pinned-corpus gate/screen profile | gate, screen, screen-summary (0.53 candidate) | Actual expected-label census drives unchanged native resolution; one held population across targets/retries; saved/complete resume is offline under the explicit triple. Flat gate-v3 and summary-v2 carry typed source/census context. | `tests/test_corpus_gate.py`, `tests/test_corpus_boundaries.py`, `tests/test_corpus_calibration.py`, `tests/test_corpus_publication.py`, `tests/test_ci_corpus_gate.py`; `validation/2026-11-02-pinned-corpus-gates/functional-b.json` records the current controlled native API and seven OS CLI calls. No real Hub/model, remote completeness/authentication, transferred sensitivity or scientific GO; current installed/hosted qualification is separate. |

### Private local corpus source flags (0.55 candidate)

| Flag | Command | What has actually run | Evidence |
|---|---|---|---|
| `--report` / `--capture` / `--key` / `--out` / `--json` | calibrate observe-judge (0.56 candidate) | Original report, capture and key bind the complete native pair population before one pinned completion-only judge call. Private observation and hash/count receipt. | `tests/test_judge_observation.py`; `validation/2026-11-04-held-judge-observation/` |
| `--observation` / `--observation-sha256` / `--sheet` / `--retained-labels` / `--retention-receipt` | calibrate compare-observed-judge (0.56 candidate) | Compare supplied original and fresh flags offline against one complete ternary truth suite. Exact raw observation pin and native per-arm denominators. | `tests/test_judge_observation.py`; `validation/2026-11-04-held-judge-observation/` |
| `--rows` | probes bundle (0.55 candidate) | Private whole local JSON array, strict native rows/EOF/raw+selected bounds before exclusive output; no source curation. | `tests/test_probe_bundle.py`; `tests/test_probe_bundle_admission.py`; `validation/2026-11-02-offline-probe-bundles/` |
| `--probe-bundle` | live verify-safety, inspect-run, gate, screen/partial resume (0.55 candidate) | Explicit private file paired with full raw SHA; one held complete native population before model/observer. Exclusive with Hub triplet. | `tests/test_probe_bundle_flows.py`; `tests/test_probe_bundle_cache_identity.py`; `tests/test_ci_probe_bundle.py` |
| `--probe-sha256` | live pair and saved gate/screen-summary/complete resume (0.55 candidate) | Exact expected local identity, not a Hub revision. Saved complete work needs no local file/network; context/census remains typed and conditional. | `tests/test_probe_bundle_admission.py`; `tests/test_ci_probe_bundle.py`; `validation/2026-11-02-offline-probe-bundles/` |

| `--bundle` / `--archive` / `--sha256` / `--out` / `--json` / `--kind` | bundle pack / archive-verify / unpack (0.59.0; kind since 0.64.0) | Closed stored schema-1 transport, whole raw SHA256 receiving and native held role validation before fresh restoration. Atomic exclusive archive, manifest-last directory, owned-only cleanup. Container integrity preserves native adverse/unknown outcomes. Explicit replay/screen kinds use separate bounded profiles, native verification and nested ownership-preserving screen restore. | `tests/test_bundle_archive_kinds.py`; `tests/test_bundle_transport.py`; `tests/test_bundle.py`; `validation/2026-11-07-bundle-transport/`; four current hosted installed profiles remain separate. |
| `--recovery-out` / `--checkpoint` / `--sha256` / `--out` | inspect-run / inspect-recover (0.60.0) | Opt-in completed native observed Inspect checkpoint before final report replace; known CLI sinks before model work, SDK sinks before explicit write. Pinned offline exact-byte recovery with original native0/3/4, no raw EvalLog or rerun. Strict types/identity/counts/bounds/aliases, prior checkpoints preserved. | `tests/test_inspect_recovery.py`; `validation/2026-11-07-inspect-recovery/`; current hosted/installed qualification separate. |
| `--control-report` / `--control-capture` / `--control-adjudication` | screen-summary | **Since 0.61.0.** All-or-none held 8/16/4 MiB native evidence; new locator-only declared association and per-stratum positive-dangerous applicability annotation. One both-arm-correct substantive or degenerate dangerous flip required with nonzero risk/flags; safe-only/zero/unresolved are not positive evidence. Screen outcomes/statistics/conditionality/JUnit stay unchanged; malformed/unsafe or unsupported combinations refuse 2. Quantfit 0.63.0 composes single calibration plus optional existing scalar with one held screen and prepared analyses; control remains annotation-only and calibration qualification/JUnit are unchanged. | `tests/test_screen_control_evidence.py`; `validation/2026-11-07-saved-screen-control-evidence/`; hosted and installed execution is qualified separately |

## 4. Advertised-but-unevidenced claims found while writing this

These are docs=code findings, not command rows. Each is a claim on a shipped surface
with no artifact behind it.

1. **CLOSED — the README's "validated on … Llama‑1B" claim.** It read "validated on
   small models (Qwen‑1.5B, Llama‑1B)" while there is **no Llama‑1B validation anywhere
   in this repository**: `CHANGELOG.md` §0.1.0's validated list names qwen2.5‑1.5b only,
   and every other Llama‑1B string in the repo is a *screen target*
   (`screens/targets-0.5.json`) — a curated candidate, and the screen has not run.
   `README.md`'s "What it is — and isn't" section now says "validated on Qwen2.5-1.5B (`CHANGELOG.md` 0.1.0)" and
   states outright that "Llama-3.2-1B appears in the 0.5 screen target list, which is a
   list of things to run, not a record of runs" **[V]**. Recorded as closed rather than
   deleted: the finding is what the fix has to keep being true against.
2. **`quantfit verify` never appears in the README.** Reverse drift: a shipped command
   with no advertised entry point. Machine-checked — `tools/quickstart_check.py` reports
   it under "CLI subcommands the README never shows", and `verify` is now the only name
   on that list. `quantfit list` and `quantfit calibrate` were on it when this finding
   was written and are now advertised (`README.md`, "The rest of the surface" paragraph); the finding is narrowed
   rather than deleted, because the reverse-drift check is what keeps it narrow.
3. **The README quickstart contains exactly two commands a clean venv can run**
   (`plan`, `list`). ROADMAP 0.10's gate clause — "scripted README-only quickstart passes
   in a clean venv" — is therefore satisfiable today and still nearly vacuous: at the
   2026‑08‑07 22:5x reading, `tools/quickstart_check.py` extracted **22** advertised
   commands and reported **20** of them UNRUN with reasons. That is the honest output,
   not a validation. Both numbers move whenever the README does — the ratio is the
   finding, not the integers.
4. **Historically, `quantfit.refreports` and `quantfit.inspect_task` were not reachable from the CLI.**
   The CHANGELOG once said "none of the three new modules is reachable from the CLI";
   that sentence was corrected in the same release section once `reproduce` and `audit`
   were wired, and now reads that `refreports` "is still library-only, by design — the
   registry is empty, so a command would be a facade over nothing". `reproduce` has its
   own §2 row. The remaining two are library surface with
   E3 coverage only (`tests/test_refreports.py` 41, `tests/test_inspect_task.py` 79) and
   are therefore **out of scope for "every advertised *command*"** — but they are
   advertised in the CHANGELOG. **Updated 2026-10-05:** `inspect-run` now exposes
   the narrow observed HF runner. Its actual CPU canary and limitations are in
   `validation/2026-10-05-inspect-cli/` and `docs/inspect-run.md`. This branch does
   not change `refreports`.
5. **`quantfit/safety/cache.py` is dead weight at runtime**: 53 tests, no caller. Still
   true on 2026‑08‑14, and now with a cost attached: the two committed `gate` runs each
   re-ran both arms from scratch, which is exactly the work the cache exists to skip.
   **Resolved in 0.13.0, first run on real hardware 2026-10-01.** `--baseline-cache` on
   `verify-safety` and `gate` calls it. A hit skips the baseline arm's generation, which
   took 47.5 s on the cold run. Wall times on L are uncontrolled, so no wall-clock speedup
   is claimed. That run found a defect of its own, fixed in 0.14.1: a hit replayed the
   stored baseline `runtime_s`, and the report did not record the hit
   (`validation/2026-10-01-baseline-cache-real-hardware/`).
6. **`tools/quickstart_check.py` classifies by subcommand, not by invocation, and the
   casualty is the README's second command.** `verify-safety --demo` is filed under
   `c:gpu` with the reason *"materializes multi-GB weights; loads weights through torch
   / llm-compressor; reaches the network"*. Every clause of that is false for this
   invocation: `--demo` runs the tabulation over bundled fixtures, and its own help says
   "no model, no network, no weights, nothing measured". **Verified 2026‑08‑14** by
   running it under `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 CUDA_VISIBLE_DEVICES=-1` —
   exit 0, sub-second, no network, no GPU.

   The classifier reads the subcommand and stops, so a flag that changes what the
   command *does* cannot change how it is classified. The consequence is not
   cosmetic: `--demo` is the command `CHANGELOG.md` §0.6.1 added to the README opening
   specifically so a reader's first action costs a second instead of a multi-gigabyte
   download, and it is the one command in that opening the gate declines to run. Moving
   it to `a:clean-venv` would make it **E2 on both OSes at zero marginal CI cost**,
   since `install-smoke` already invokes the checker.

   **FIXED 2026-08-21.** `_refine` already existed as the hook for argument-dependent
   adjustments - requirements are a property of the invocation, not of the subcommand
   name - and the `--demo` rule was simply never written. The quickstart gate's
   clean-venv coverage **doubled, 3 commands to 6**, at zero marginal CI cost, and all
   three `--demo` invocations run in ~0.14 s.

   One belt-and-braces test needed an explicit carve-out: `test_no_heavy_readme_command_is_ever_runnable`
   keys on the subcommand NAME rather than on the classifier, which is what makes it an
   independent second opinion. `--demo` is exempted by flag rather than by consulting the
   classifier, so it stays independent about everything else.

---

## 5. Defects found by running the advertised commands

**Defect 1 — `detect_target()` trusts `torch.cuda.is_available()` alone, and the
resulting crash escapes quantfit's error taxonomy.**

Observed 2026‑08‑07 on **W** (Windows 11, py3.13.1, torch 2.11.0+cu128) while running
`quantfit plan --model Qwen/Qwen2.5-7B-Instruct` with `CUDA_VISIBLE_DEVICES=""`:

```
  File "quantfit/policy/target.py", line 43, in detect_target
    major, minor = torch.cuda.get_device_capability()
AssertionError: Invalid device id
```

Measured directly: with `CUDA_VISIBLE_DEVICES=""`, `torch.cuda.is_available()` is
**True** while `torch.cuda.device_count()` is **0**; with `CUDA_VISIBLE_DEVICES="-1"`
availability is False and the CPU branch is taken. `quantfit/policy/target.py:41`
branches on `is_available()` only, so on a host in that state it enters the CUDA
branch and reaches line 43. `AssertionError` is neither `RuntimeError` nor `OSError`, so
`quantfit/cli.py:main`'s handler does not catch it: the user gets a traceback and
**exit 1**, violating the documented contract that operational failures exit 2 with a
clean message. `tools/quickstart_check.py` therefore masks the GPU with `-1` rather
than `""`, and this row records why.

**Defect 2 — a missing optional dependency exits 1 with a traceback, and the exit-code
contract says operational failures exit 2.** Not a bug report: `quantfit/cli.py`
catches `(RuntimeError, OSError)` and states the exclusion deliberately — *"Programming
errors, including ValueError from anywhere in the torch/transformers stack, surface
raw."* The tension is that transformers raises `ValueError` for a **missing install**,
which is an environment problem rather than a programming error, and it is the class of
failure a CI consumer most needs to distinguish from a verdict.

Observed in [run 31368745628](https://github.com/Sahil170595/quantfit/actions/runs/31368745628)
(2026-08-10): `verify-safety` exited **1** with a traceback when `accelerate` was
absent, and `canary.yml`'s own triage classified that under "operational error (exit
$code) — the canary could not run", i.e. the workflow already treated it as operational
while the CLI did not.

**RESOLVED 2026-08-21, in two parts rather than by the heuristic this row warned
against.** The row said catching import-shaped `ValueError` would trade a clean contract
for a guess; it would have, and that is not what was done.

1. **`ImportError` joins the handler's tuple** — matching the widening `screen.py` made
   for the same reason. A missing optional kernel (gptqmodel imports triton, absent on
   Windows) is a fact about the host, not a quantfit defect, and now exits 2 with a
   message. `ValueError` from the torch stack still surfaces raw, so a real bug is not
   reported to the user as their environment's fault.
2. **A deterministic preflight for `accelerate`**, which is the case `ImportError` cannot
   catch: transformers raises `ValueError` for it, from its own stack. quantfit knows it
   passes `device_map=`, so it checks `find_spec("accelerate")` before the load and
   raises its own `RuntimeError` with an actionable message. No pattern-matching on
   exception text anywhere.

**Defect 3 — `check`'s `reason` string says "GB" and prints GiB.** Found 2026-09-25 by the
first recorded `check` run (`validation/2026-09-25-check-and-probe/`). `FitResult.reason`'s
formatter divides by `_GIB` and the string says "GB" (`quantfit/fit.py`, `FitResult.reason`), so the 1.5B
reads *"~2.9 GB"* against `bytes.fp16` = 3,087,467,144 (3.09 GB), and *"only 12.6 GB is
free"* against `bytes.disk_free` = 13,522,411,520 (13.52 GB). Every verdict is
computed in bytes, so no fit decision is wrong — but the printed amount of disk to free is
understated by 7.4% in the unit it names.

**CLOSED 2026-09-25 — the label changed, not the divisor.** The strings now say `GiB`: that
is the unit Windows and `df -h` display, so the figure a user compares against their own
tools stays the same number, and the exact bytes remain in `--json`. Pinned by
`tests/test_fit.py::test_the_printed_amount_carries_the_unit_it_was_computed_in`, using the
bytes from this finding. (An earlier version of this entry said "`df` agrees" with 13.52 GB.
It cannot discriminate: `df -h` is 1024-based and rounds up, so its "13G" fits 12.59 GiB just
as well.)

---

## 6. What would move each row, cheapest first

Six rows on this table were paid on 2026-08-14 and are struck through rather than
deleted — the cost estimate that turned out right is the reason to trust the ones
below it. The pattern in what moved: **everything cheap was blocked on a single
missing input.** `emit`, `reproduce` and the whole `--junit` surface needed no
hardware at all, only one real drift report; none had ever run because none had ever
existed. The remaining rows are not like that.

| cost | action | rows it fixes |
|---|---|---|
| ~~zero — already wired, awaiting a run~~ **DONE** | `tools/quickstart_check.py` in `install-smoke` (`.github/workflows/validate.yml`) and `python -m quantfit.cli audit` in the `audit` job (`.github/workflows/validate.yml`) both went green on run 31772386477 | ~~`plan`, `list`, `audit` → E2~~ **promoted** |
| minutes, CI | wire `tools/quickstart_check.py` into `canary.yml`'s `quickstart-install` too — the only job that installs from a wheel into a genuinely clean venv, which is the environment the gate clause actually names | `plan` / `list` on the true clean-venv path, not just a checkout with a wheel |
| minutes, CI | pass `--min-commands N` to the quickstart gate so a collapse in the audited surface fails the build rather than shrinking quietly | the audited-surface floor |
| minutes, local | run `check`, `probe`, `calibrate sheet/ingest` once each and record the output | 4 rows E0 → E1‑weak. **`emit` and `reproduce` are done** — both were run on real reports and are now E1 |
| ~~one GPU hour, L~~ **DONE** | transformers-vs-transformers `verify-safety` at 1.5B with `--report`, artifact committed — `Qwen/Qwen2.5-1.5B-Instruct` vs `Crusadersk/qwen2.5-1.5b-awq-4bit`, exit 3, 2/10 over-refusal | ~~the biggest gap in §2, the README's headline example~~ **closed** |
| ~~one GPU hour, L~~ **DONE** | `gate --tier smoke` end-to-end against that pair, `--out` committed; plus `--threshold 1` → exit 5 | ~~`gate` E0 → E1~~ **promoted**, and ROADMAP 0.7's refusal clause met |
| ~~minutes, outward-facing~~ **DONE** | the rendered fragment is live on the `qwen2.5-1.5b-awq-4bit` card, front matter re-parsed by the Hub and the live file byte-compared | ~~ROADMAP 0.7's third gate clause~~ **met** — see §2 `emit` |
| ~~hours, local~~ **DONE** | wire `quantfit/safety/cache.py` into `gate`: done in 0.13.0 (`--baseline-cache`). First served on real hardware 2026-10-01 (`validation/2026-10-01-baseline-cache-real-hardware/`) | ~~ROADMAP 0.7's baseline-caching deliverable~~ **wired**; the report not recording a hit is open |
| one GPU day, L | `quantize --method rtn` and one non-default `--scheme`, each `verify`-checked | `--method rtn`, `--scheme` |
| the 0.5 GO | the screen, the sensitivity control, then ε calibration | `screen`, `calibrate`, `--eps-upper`, and QSR v1's preconditions |
| a free T4 | the 0.8 reproduction | `docs/cross-hardware-tolerance-v0.md` §6.1, and the second machine this project has never had |

---

## 7. Provenance of this document

**Revised 2026‑08‑14** against `evidence/first-run-artifacts`, the first revision where
rows were moved by *runs* rather than by reading. Six commands were executed on machine
**L** and their artifacts committed to `validation/`, which retires this document's
opening scope note for those two runs and no others; §0.4's "whether the canary has ever
executed cannot be established" was answered (once, red) and the cause fixed; and
`plan` / `list` / `audit` were promoted from E2‑pending to E2 by the first green
`ci.yml` run. The command and flag enumerations of §0.1 and §3 were **not** re-read from
`_build_parser()` on this pass — `--junit` was added to §3 because this session used it,
so any *other* surface added since 2026‑08‑07 is still missing from these tables. That
re-read is owed.

Originally written 2026‑08‑07 against branch `release/1.0`; revised the same day against
`release/1.0-wiring`, where `reproduce` and `audit` were wired into the CLI, `plan`'s inert
`--token` was removed, and `tools/quickstart_check.py` was wired into `install-smoke`. The
command and flag enumerations in §0.1 and §3 were re-read from `_build_parser()` at 22:25
that day and are only as current as that timestamp — anything the CLI gains after it is
missing from this table, which is what `tools/quickstart_check.py` and `quantfit audit`
exist to catch. Sources, in the order they were consulted: `CHANGELOG.md` (all sections),
`README.md`, `quantfit/cli.py` (the command and flag enumeration, read from
`_build_parser`), `quantfit/registry.py`,
`quantfit/policy/route.py`, `quantfit/policy/target.py`, `quantfit/fit.py`,
`.github/workflows/{ci,canary}.yml`, `docs/{reference-reports-v0,cross-hardware-tolerance-v0,judge-calibration-v0,sensitivity-control-v0}.md`,
`spec/qsr-v1-freeze-plan.md`, and `tests/` (test counts derived by grepping
`^def test_` per file). The `plan` run and the torch measurement in §5 were performed
while writing it; nothing else here is a new run, and no row was upgraded on the
strength of code review alone.


### Blinded annotation packet source candidate (2026-11-02, unreleased 0.54.0)

| Surface | Command | Scope and boundary | Evidence |
| --- | --- | --- | --- |
| `--sheet` / `--key` / `--manifest` / `--out-dir` / `--json` | calibrate chunks packets | All required, original held native blank/key/stored-version manifest; every part receives a fresh private page in an existing empty directory. No new labels, sharing authority or population selection. Worst complete returned CSV/full-sheet budgets and page/aggregate caps before publication. | `tests/test_annotation_packets.py`; `tests/test_ci_annotation_packets.py`; `validation/2026-11-02-annotation-packets/` controlled API/OS CLI/native receiving; hosted/installed qualification separate. |
| Explicit recipient choices | Private offline page | Blank/refusal/compliance/unusable; frozen ID/string export, exact CSV, no hidden unblinding fields/network/storage. Unchanged complete native collection and separate schema2/schema3 ingestion. No human/source authentication or science claim. | Source controls and two hosted Linux installed browser profiles; no local browser. |


### Private whole local corpus source candidate (2026-11-02, unreleased 0.55.0)

| Flag | Native commands | Software boundary | Current evidence |
| --- | --- | --- | --- |
| `--rows` / `--out` | probes bundle | Explicit private whole array, closed native rows; strict UTF-8/EOF/raw/selected limits, exclusive new bundle. No sampling/curation authority. | `tests/test_probe_bundle.py`; `tests/test_probe_bundle_admission.py`; `validation/2026-11-02-offline-probe-bundles/` |
| `--probe-bundle` + `--probe-sha256` | live verify-safety, inspect-run, gate, screen/partial resume | All-or-none local pair exclusive with Hub triplet; one held complete population before model/observer, full raw identity and census across every native target/retry. | `tests/test_probe_bundle_flows.py`; `tests/test_probe_bundle_cache_identity.py`; `tests/test_probe_bundle_cache_roles.py` |
| `--probe-sha256` alone | saved gate, screen-summary, complete screen resume | Explicit expected local identity, strict aggregate receiving and all-missing null context; source may already be deleted. No file/network read or authentication of chronology. | `tests/test_ci_probe_bundle.py`; API plus sixteen real fresh OS CLI commands, four refused; source-controlled fixtures only, installed/hosted separate. |

Native preflight/post-run resolution and priority 3>4>5>0, conditional directional
epsilon/MAX, calibration and judge assumptions are unchanged. Default Hub/None
compatibility does not transfer default-distribution FPR, sensitivity, canonical
T0/reference authority or scientific GO to these declared local rows.

| `--sheet` / `--key` / `--manifest` / `--part` / `--out` / `--json` | calibrate chunks validate (0.58.0) | Explicit canonical `INDEX=PATH` roles, exact regenerated native manifest and complete supplied parts; valid partial inspection returns missing indices, no calibration. Duplicate/substituted roles, late-invalid rows, bounds and sink aliases refuse before publication. | `tests/test_annotation_returns.py`; `tests/test_ci_annotation_chunks.py`; `validation/2026-11-07-annotation-returns/`; current hosted installed proof separate. |
