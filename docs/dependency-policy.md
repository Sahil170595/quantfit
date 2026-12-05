# Dependency policy — what is bounded, what is not, and who is allowed to move a cap

**Status: policy, and enforced.** Every rule in this document is checked by
`tests/test_dependencies.py`. Where the two disagree, the test is the one that runs and
this file is the bug. The reverse also holds and is stated so it is not mistaken for
completeness: that file contains checks this document has no section for (requires-python
vs classifiers vs the CI matrix, extras named in prose). It is
this policy in prose, not a line-by-line mirror of the suite.

The bound the repo did not satisfy when this document was first written — an uncapped
`gptqmodel` — has since been capped; §4 records what closed and what did not.

**Scope.** This document covers ROADMAP 0.10's "dependencies bounded" clause and the
supply-chain surface that sits next to it. "Every requirement" means the hard set, every
extra, **and `[build-system].requires`** — a group that escaped this policy entirely until
§3.6 was written, which is the same failure mode §1 exists to prevent. It makes no claim
about the QSR spec, which is **not frozen** — `spec/qsr-v1-freeze-plan.md` is the blocking
ledger for that and nothing here changes it. It also makes no claim that any command has
been hardware-validated; §8 states what this policy does *not* cover so the gap is visible
rather than implied.

### Confidence legend

Every factual claim carries one of these marks. Unmarked prose is reasoning about marked
claims, never a new claim.

- **[V]** verified in this working tree at the named `file:line` or `file:symbol`, or read
  from installed package metadata in a full-dependency environment.
- **[I]** inferred from marked facts, not observed.
- **[?]** open — a decision or a measurement that does not exist yet, named with what
  would resolve it.

---

## 1. The rule

The standing ROADMAP rule, applying to every milestone, is
`ROADMAP.md:10` **[V]**:

> upper-bound dependency pins + a weekly runtime canary (CPU oneshot on a toy model, plus
> a clean-venv quickstart install from the lockfile)

and its risk-register twin, `ROADMAP.md:116` **[V]**:

> **Upstream churn** (llm-compressor, llama.cpp near-daily releases) — upper-bound pins,
> weekly runtime canary including the quickstart install path.

**The canary is not the drift detector, and 2026-09 showed it.** It runs the verify-safety
path on a toy model; it does not run the unit suite, where the tripwires live
(`test_every_generate_config_field_is_classified`,
`test_a_major_boundary_crossed_under_an_exemption_is_recorded`). inspect_ai 0.3.264 shipped
on 2026-09-16 and broke that suite; the canary was green on 2026-09-21; nothing noticed until
a PR ran CI on 2026-09-26. The independent `drift.yml` now runs **daily on a schedule**, so a range that resolves
to something new trips its guard without a push; baseline validation stays locked.

Read literally that is "cap everything", which is wrong for at least one dependency
(§3.1). The rule this project actually enforces, and the one `tests/test_dependencies.py`
implements, is:

> **Every declared requirement — hard, optional, or a build requirement — carries an
> upper bound, OR appears in a named exemption table with a stated reason and a class.
> There is no third state.**

An unbounded, unexempted requirement is a test failure. Not a warning, not a TODO. The
exemption table lives in `tests/test_dependencies.py:_EXEMPTIONS` so that the
justification and the enforcement cannot drift apart into two files. Three tests apply the
rule to the three groups: `test_every_hard_dependency_is_bounded_or_exempt`,
`test_every_optional_dependency_is_bounded_or_exempt`, and
`test_every_build_requirement_is_bounded_or_exempt` **[V]**.

**A cap is a claim about a validated run, not a guess.** The second half of the standing
rule — "the cap moves only after a validated run on the new minor" — is what makes a cap
mean something. §5 states what that run is, concretely, per dependency class.

**And a cap is the only instrument that stops a major version change.** The two things an
upper bound would have covered, which the exemptions below do not, are recorded rather
than argued away — see §3.7. A floor is not a substitute for a cap, and in this repo most
of the floors cannot even bind.

---

## 2. What is bounded today

Read from `pyproject.toml` **[V]**:

| requirement | group | cap | why this one churns |
|---|---|---|---|
| `filelock>=4.3.0,<5` | hard | `<5` | public installs and hosted validation require the patched version for [GHSA-jcqr-c9r9-vgjh](https://github.com/advisories/GHSA-jcqr-c9r9-vgjh), which supports [Python 3.11+](https://pypi.org/project/filelock/4.3.0/) **[V]** |
| `setuptools>=84.1.0,<85` | hard | `<85` | Torch already requires setuptools at runtime; the raised floor excludes the Windows legacy-install path escape **[V]** |
| `datasets>=3.0,<=5.0.1` | hard | `<=5.0.1` | preserves the admitted ceiling removed by the llmcompressor 0.14.0.1 security hotfix; later releases require qualification **[V]** |
| `accelerate>=1.0,<=1.15.0` | hard | `<=1.15.0` | preserves the prior compressor ceiling without admitting unqualified patches **[V]** |
| `llmcompressor>=0.5,<0.15` | hard | `<0.15` | the modifier/oneshot API churns across minors; `backends/compressed_tensors.py` imports `AWQModifier`, `GPTQModifier`, `QuantizationModifier`, `SmoothQuantModifier` and `oneshot` by path **[V]** |
| `inspect-ai==0.3.269` | `inspect` | `==0.3.269` | `quantfit/inspect_task.py` depends on `inspect_ai` internals (`SampleScore`/`Score`/`Value`, `inspect_ai.score`, the epoch-reduction behaviour of `Score.value`); the public model/score/lifecycle API and installed consumers are qualified against exactly 0.3.269 **[V]** |
| `gguf>=0.10,<1.0` | `gguf`, `dev` | `<1.0` | pre-1.0 and tracks llama.cpp; the enums quantfit reads are append-only in practice, so `<1.0` is the honest cap **[V]** |
| `ruff>=0.16,<0.17` | `dev` | `<0.17` | 0.16.0 shipped new default rules mid-cycle and broke a green branch **[V]** |
| `gptqmodel>=7.1,<8` | `awq` | `<8` | held for transformers' `AwqQuantizer` internals; see §4, where the cap is closed but the floor is not **[V]** |

**Hosted validation now uses a complete hash lock.** `tools/ci/uv.lock` fixes the
transitive graph, including build requirements, on Linux and Windows for the advertised
Python versions. Baseline and release builds disable PEP 517 isolation and install the
candidate into the locked runtime with `--no-deps --no-build-isolation`; `pip check`
checks the installed candidate metadata, rather than comparing copied YAML requirements.
The preserved weekly canary also uses this graph. `.github/workflows/drift.yml` resolves
fresh dependencies independently and runs the suite plus the vulnerability audit **[V]**.
`tools/ci_constraints.py` remains a manual subset-install helper, not the baseline lock.
It uses the installed `packaging` parser to evaluate markers for its running interpreter;
generate and consume its constraints with the same Python. Locked tooling includes the
parser and the historical `tomli` fallback; missing manual bootstrap parsers produce exit 2.

The compressor cap permits 0.14.0 so the runtime can select patched Torch 2.13.0 and
Accelerate 1.15.0. Compressor 0.12 restricts Torch to at most 2.12; 0.13 restricts
Accelerate to the affected 1.14 release. The dated security exception in §5 records
why the cap changed and limits what was qualified. The hosted CPU backend and canary receipts are
recorded in `validation/2026-10-04-hosted-ci/`. This change does not establish GPU or
AWQ/GPTQ qualification. Complete release candidates repeat the hosted CPU checks.

---

## 3. What is deliberately unbounded, and why

**Eight** declared requirements carry no upper bound **[V]**: six under `[project]`
(`torch`, `transformers`, `huggingface_hub`, `psutil`, plus dev-only `pytest` and `scipy`)
and **two under `[build-system].requires`** (`setuptools>=77`, `wheel`). All eight are
exempt below. The 2026-10-22 maintenance moved datasets and accelerate from inherited
bounds to the direct ceilings in §2, retaining the previously admitted boundary.

Filter behind that count: every string in `[project].dependencies`,
`[project.optional-dependencies].*` and `[build-system].requires` whose specifier set
contains no `<`, `<=`, `==` or `~=`. `gguf` is declared twice (`dev` and `gguf`) with an
identical cap and is counted zero times because it is bounded, not because the duplicate
was dropped; `test_a_dependency_declared_twice_carries_the_same_specifier` is what keeps
those two copies identical **[V]**.

Each exemption carries a **class**, and each class is falsifiable in a different way. The
tests do not take the reasons on trust — they check the premise each reason rests on.

### 3.1 `BUILD_SELECTED` — a cap would fight the user's build

**`torch>=2.4`.** torch wheels are selected by *index* as much as by version: the canary
installs from `https://download.pytorch.org/whl/cpu` (`tools/ci/pyproject.toml`)
**[V]**, and a user with a CUDA or ROCm box installs the wheel matching their driver. An
upper cap in quantfit's own metadata can refuse that wheel, or silently resolve a user
down onto a build their hardware does not want — a worse and much harder-to-diagnose
failure than the API break the cap would have prevented.

**That argument stands alone, and the exemption now says only that.** It does not depend on
any parent: even if nothing else bounded torch, quantfit still must not cap it, because the
failure a cap causes is worse than the failure it prevents. This is the one dependency where
the literal reading of `ROADMAP.md:10` is wrong, and it is stated here rather than quietly
ignored.

**The separate parent-bound fact is a sub-claim, and it is now machine-checked.** The upper
end of a *default* install is closed by the capped `llmcompressor` (`torch<=2.14.0,>=2.10.0`
**[V]**, §3.2). That used to be prose in the exemption's reason with nothing verifying it —
a claim the class system could not check, sitting inside a `BUILD_SELECTED` entry. The entry
now carries the resolution chain `llmcompressor → torch`, and both premise tests
(`test_parent_bounded_exemptions_root_in_a_dependency_quantfit_itself_caps` and
`test_parent_bounded_premises_hold_against_installed_metadata`) run over **every** entry that
names a chain, not only the `PARENT_BOUNDED` ones **[V]**. The sub-claim is scoped: it holds
where `llmcompressor` is installed; the lighter source roles in §3.2 omit it.

The surface quantfit actually uses is narrow and long-stable: `.to(device)`, dtype
introspection, and `torch.cuda` queries **[V]**. Unlike psutil's (§3.3), that surface claim
is **not** machine-checked, and the exemption says so. **[?]**

### 3.2 `PARENT_BOUNDED` — an already-capped dependency does the bounding

`llmcompressor` is a **hard** dependency, so every default `pip install quantfit` resolves
it, and quantfit caps it at `<0.15`. llmcompressor in turn constrains its own stack at
**both** ends for the remaining exemptions. Read from installed
`llmcompressor==0.14.0.1` metadata **[V]**:

```
torch<=2.14.0,>=2.10.0
transformers<=5.17.0,>=5.15.0
```

Those are `<=` pins on exact versions. Adding an independent quantfit cap on top would not add safety; it would add a
second opinion that can be *unsatisfiable* against llmcompressor's own upper pin, and an
unresolvable install is harder to diagnose than a caught API break.

| requirement | chain that bounds it |
|---|---|
| `transformers>=4.56` | `llmcompressor` → `transformers` **[V]** |
| `huggingface_hub>=0.25` | `llmcompressor` → `transformers` → `huggingface-hub` (`transformers==5.17.0` declares `huggingface-hub<2.0,>=1.5.0`; `datasets==5.0.1` declares `huggingface-hub<2.0,>=0.25.0`) **[V]** |

**The chain is checked, not asserted.** `test_parent_bounded_premises_hold_against_installed_metadata`
walks each link and re-reads the bound from that package's own metadata. This is not
decorative: the first draft of the exemption table claimed `llmcompressor` bounds
`huggingface_hub`, and the test rejected it — llmcompressor declares no constraint on
`huggingface_hub` at all **[V]**. The entry now names the real two-link chain. Separately,
`test_parent_bounded_exemptions_root_in_a_dependency_quantfit_itself_caps` fails the moment
`llmcompressor` loses its own cap, because every entry in this class collapses with it.

The 0.14.0.1 hotfix removed datasets/accelerate upper bounds along with the Pillow cap.
The installed-metadata premise test caught both lost bounds. Quantfit now caps those
two directly at `<=5.0.1` and `<=1.15.0`, with the original public floors unchanged; they
are no longer parent-bound exemptions. `test_compressor_hotfix_retains_qualified_dependency_ceilings`
accepts the qualified versions and rejects the next patch releases **[V]**.

**Scope of the argument.** Parent bounds hold on the full-dependency install path.
The source unit and numerical roles intentionally omit the compressor; their versions are
fixed by the complete CI lock instead. Installed-artifact, consumer-action, dependency
audit, backend qualification and canary roles use the full locked runtime. `pip check`
validates that the candidate's published dependency metadata accepts that runtime **[V]**.
Fresh resolution is exercised independently by the daily drift workflow.

**The floors named above cannot bind, and that is the sharpest limitation in this section.**
The transformers entry used to argue that the `>=4.56` floor in `pyproject.toml` was "the
correct instrument" for the `torch_dtype → dtype` break, i.e. the substitute for the cap it
does not have. It is not an instrument at all on the path this exemption is about:
`llmcompressor` requires `transformers>=5.15.0`, so on any default install the parent's floor
is the binding one and quantfit's `>=4.56` is unreachable. The same is true of every floor in
this class, read from installed metadata **[V]**:

| quantfit declares | the chain already requires | so quantfit's floor is |
|---|---|---|
| `torch>=2.4` | `llmcompressor` → `torch>=2.10.0` | inert on a default install |
| `transformers>=4.56` | `llmcompressor` → `transformers>=5.15.0` | inert |
| `huggingface_hub>=0.25` | `llmcompressor` → `transformers` → `huggingface-hub>=1.5.0` | inert |

The lighter source roles do not claim full-runtime acceptance; that proof comes from
the installed wheel/sdist and backend jobs. Their complete graph is still locked.

`test_floors_that_cannot_bind_are_recorded_not_discovered` computes this table from
installed metadata and pins it **[V]**. It deliberately does **not** fail on the three above:
raising a floor is itself a claim that the new version was validated (§5), and this file does
not own `pyproject.toml`. What it fails on is a *new* inert floor, or one of these three being
raised without the record being updated. **[?]** Raising all three to their parents' floors is
the obvious fix and needs a run to justify; it is a maintainer decision, listed in §5.

**`accelerate` deserves a separate note.** It is a hard dependency that quantfit imports
**nowhere** — asserted by `test_accelerate_is_declared_but_never_imported` **[V]**. The
`device_map="auto"` offload path that justified it was deleted at 0.3 (`CHANGELOG.md:346`,
`ROADMAP.md:24`) **[V]**, and the only surviving mention is a comment at
`backends/compressed_tensors.py:93` saying it is not used **[V]**. The no-import test remains. The 2026-10-22 maintenance conservatively retains the
declaration and its prior admitted ceiling as a direct cap; deciding whether to delete
the dependency is separate work. Restoring an import still forces this section to be
reviewed on purpose.

### 3.3 `LEAF_SINGLE_CALL` — one call, no surface to break

**`psutil>=5.9`.** One call site and one API: `psutil.virtual_memory().available` at
`quantfit/fit.py:143` **[V]**. psutil is a leaf C extension with no plugin or entry-point
surface, and that call has been stable since 5.x. The premise is enforced —
`test_psutil_is_used_through_exactly_one_api` asserts the set of `psutil.*` attributes the
package touches is exactly `{virtual_memory}`, so widening the usage retires the exemption
automatically rather than silently.

This is the weakest exemption in the table, and it is the cheapest to withdraw: capping
psutil costs nothing operationally. It is exempt rather than capped only because a cap
would have to be moved on a schedule set by a dependency quantfit barely uses. **[?]**

### 3.4 `ORACLE` — capping it would make the cross-check circular

**`scipy>=1.11`** (`dev` only). scipy exists in this project for exactly one purpose: to be
the *independent* reference implementation. `tests/test_stats_scipy.py` cross-checks
`safety/verify.py:wilson_interval` (with `_Z_95 = 1.959963984540054`) against
`scipy.stats.binomtest(...).proportion_ci(method="wilson")` to 1e-9 **[V]**.

Pinning the oracle to a version quantfit chose is precisely the circularity that
cross-check exists to rule out. The claim worth having is "whatever scipy ships **today**
still agrees with our Wilson interval", and a cap converts it into "the scipy we picked
agrees", which is nearly worthless. No user install resolves scipy.

### 3.5 `DEV_HARNESS` — dev-only, and a break is caught by the run that causes it

**`pytest>=8.0`** (`dev` only). No user install resolves pytest, so a break affects zero
installs and surfaces in the same CI run that introduces it. The suite uses only the most
stable surface — plain `assert`, `tmp_path`, `monkeypatch`, `pytest.raises`,
`importorskip`. The evidence rather than the assumption: the **8 → 9 major bump has already
been absorbed in this tree with no test change** **[V]**.

`test_dev_only_exemptions_are_not_imported_by_the_package` enforces the "dev-only" half of
both §3.4 and §3.5 — the dependency must be declared in an extra, never in the hard set,
and must not be imported by any module under `quantfit/`.

### 3.6 `BUILD_BACKEND` — build-time only, and the build runs

**`setuptools>=84.1.0` and `wheel`**, from `[build-system].requires` **[V]**. This group is here
because it was **missing**: two unbounded requirements that no test read, that no section
of this document mentioned, and that the §3 count did not include. "It is only the build"
is a reason for a different exemption *class*, not a reason to sit outside the policy —
`[build-system].requires` is normally resolved by the PEP 517 frontend on an sdist
install or build. Hosted baseline validation disables isolation and uses the locked
build requirements; user installs and the deliberate drift lane still resolve live.

The argument has two halves and only the second is load-bearing:

- **Build isolation is a separate resolver domain.** The frontend normally resolves build
  requirements into a throwaway environment. That does not constrain Torch's separate
  runtime setuptools requirement, so quantfit now declares the bounded runtime floor
  `setuptools>=84.1.0,<85`. This exemption applies only to the build requirement **[V]**.
- **A break fails a build that actually runs, before a user sees it.** This is the premise,
  and it is checked rather than assumed:
  `test_build_backend_exemptions_rest_on_a_wheel_build_in_ci` reads both workflows and fails
  if either stops running `python -m build` **[V]**. Both do today —
  `.github/workflows/validate.yml` builds on Linux and installs wheel/sdist on Linux
  **and** Windows. `.github/workflows/canary.yml` builds weekly with locked tooling **[V]**.

`setuptools>=84.1.0` excludes GHSA-xmj3-9gf7-h52w and includes the PEP 639 license-expression
support required by this metadata **[V]**. `wheel` carries **no specifier of any kind** and
setuptools has vendored its own wheel handling for years, so it is very likely dead weight
rather than a bound worth setting **[I]**. The exemption records that *capping* is not the
answer; the honest fix is to **delete** it, which is `pyproject.toml`-owner work — the same
shape as `accelerate` in §3.2.

### 3.7 What a cap would have covered, and these exemptions do not

Two consequences follow from having no upper bound, and neither is fixed by any argument
above. They are recorded mechanically instead of being left implicit.

**Floors that cannot bind** — §3.2's table. Five of the five chain-bearing floors are inert
on a default install.

**Major version boundaries crossed with nothing stopping them.** A cap is the only
instrument that prevents a major change; these requirements deliberately have none, so what
is recorded. The previous metadata snapshot recorded transformers 5.10.1 and datasets
4.8.5; the current hosted lock records the following graph **[V]**:

| requirement | declared floor | resolves to | crossed |
|---|---|---|---|
| `transformers` | `>=4.56` | 5.17.0 | **4 → 5**, hard dependency |
| `huggingface_hub` | `>=0.25` | 1.31.0 | **0 → 1**, hard dependency — the largest relative jump here |
| `psutil` | `>=5.9` | 7.2.2 | 5 → 7, but the single call site is premise-tested (§3.3) |
| `pytest` | `>=8.0` | 9.0.3 | 8 → 9, and this one **is** recorded — the absorbed bump is §3.5's evidence |

No direct cap stopped these crossings. The parent bounds still hold; validation is a
separate claim. Datasets previously crossed 3 → 5 under an exemption; it is now directly
capped at 5.0.1. Its narrow datasets-5 registry update remains tied to the pinned
probe-corpus canary in `validation/2026-10-04-hosted-ci/`, not general datasets compatibility.
`test_a_major_boundary_crossed_under_an_exemption_is_recorded` pins the observed major
list; a further crossing fails until its scope is recorded **[V]**. Public floors were
not raised, and this does not validate every API of those dependencies.

---

## 4. `gptqmodel`: the cap is closed, the floor is not

**`pyproject.toml:52` now declares `awq = ["gptqmodel>=7.1,<8"]` **[V]**, and
`tests/test_dependencies.py::test_every_optional_dependency_is_bounded_or_exempt` passes.**
This section is kept rather than deleted because the reasoning is what makes the cap
defensible, and because only half the problem closed.

Why it qualifies for no exemption class in §3, which is why it had to be capped:

- Not `PARENT_BOUNDED`: nothing quantfit declares constrains it. `llmcompressor==0.12.0`
  does not require `gptqmodel` at all **[V]**.
- Not `BUILD_SELECTED`: it is an ordinary PyPI wheel, not an index-selected accelerator build.
- Not dev-only: `quantfit[awq]` is a user-facing extra, documented in
  `docs/reference-reports-v0.md:140` as the install a first-party AWQ artifact needs **[V]**.
- The role it plays is the exact shape that got `inspect-ai` capped: it exists to satisfy
  **transformers' `AwqQuantizer` internals**, which refuses to load autoawq checkpoints
  without it (`pyproject.toml:47-49`) **[V]**. A dependency held for another library's
  internals is the least stable kind there is. **[I]**

**What closed.** The cap. `<8` claims only that 8.x is unvalidated, which is true, and it
is now the thing that stops a silent major change on a user-facing extra.

**What did not close: the floor is still not backed by a run.** The floor was raised from
`>=1.0` to `>=7.1` in the same change **[V]**. That direction is right — the resolvable
version in a full-dependency environment is `gptqmodel==7.1.0` **[V]**, and `>=1.0` was six
majors below it with no quantfit run ever having validated 1.x — but raising a floor is
itself a claim that the new version works, and **no AWQ screening run has happened**. The
comment at `pyproject.toml:48-51` is precise about what the number actually rests on: 7.x is
what the screen's AWQ row was *curated* against, and "the loader path it backs is exercised
by no hermetic test" **[V]**. Curation is not a run.

For the record on the floor's history: stale build metadata in this tree
(`quantfit.egg-info/requires.txt`, `PKG-INFO` `Version: 0.2.0`) records `gptqmodel>=2.0` as
a *hard* dependency **[V]**, so the floor has moved down and then up without a run behind
any of the three values. (That file is build output, not tracked source; it is cited only
as evidence about the floor's history.)

**[?]** What would substantiate it is one load of a first-party AWQ checkpoint through the
transformers path — §5's row for this dependency — on the same hardware ROADMAP 0.5's
screen still needs. Until then the floor is a known unsubstantiated value, and this section
says so rather than letting the closed cap imply the whole entry is settled.

---

## 5. What "a validated run on the new minor" means

A cap moves when someone has *run* something, not when a bot opens a PR. Concretely, per
class:

| dependency | what must run before the cap moves | who can run it |
|---|---|---|
| `llmcompressor` | one `quantfit quantize` on the compressed-tensors path (AWQ or GPTQ) that completes and produces a loadable artifact, **plus** a `verify-safety` pair over that artifact whose report validates against the schema | anyone with a GPU that fits a ~1.5B pair |
| `gguf` | the GGUF arm tests, which craft and read real GGUF files (`tests/test_gguf_arm.py`), **plus** one real quantize+verify pair, since the enums are read from file metadata and never from filenames (spec §3.2) **[V]** | CPU-only is sufficient |
| `inspect-ai` | `tests/test_inspect_task.py:test_inspect_run_reproduces_tabulate` green on the new minor — the runner depends on `inspect_ai` internals, so that parity against `verify._tabulate` is the whole claim (`pyproject.toml:53-59`) **[V]** | CPU-only; CI installs it for exactly this reason |
| `ruff` | `ruff check quantfit tests tools` and `ruff format --check quantfit tests` green on the new minor, locally, before the cap moves in `pyproject.toml`. **The hosted tooling role locks it**: update `tools/ci/pyproject.toml` and regenerate `tools/ci/uv.lock` with the cap **[V]** | anyone |
| `gptqmodel` | one load of a first-party AWQ checkpoint through the transformers path, i.e. the `quantfit[awq]` install actually doing its job. **This is the run the §4 floor is still waiting on** | GPU |
| `setuptools` (§3.6) | nothing extra: the wheel/sdist build in `validate.yml` `distribution`, installed-artifact jobs and `canary.yml` `quickstart-install` ARE the validation, which is why the exemption exists **[V]** | CI |

**Dated security exception — 2026-10-04.** The user authorized complete hosted-runner
CI improvements. Its real installed-graph audit exposed Torch <=2.12.1
(GHSA-rrmf-rvhw-rf47), Accelerate <=1.14.0 (GHSA-4j2p-28q2-5m79), and Pillow 12.2.0
advisories. Compressor 0.12 prevents patched Torch and 0.13 prevents patched Accelerate.
Keeping those caps would retain the affected baseline. The cap therefore permits 0.14
with a hash-locked Torch 2.13.0 / Accelerate 1.15.0 / Pillow 12.3.0 runtime, conditional
on the hosted numerical, metadata, audit, real RTN packed-artifact/reload/inference and
cold corpus/determinism checks. Receipts live in `validation/2026-10-04-hosted-ci/`.
This exception establishes only the hosted CPU scope; the GPU AWQ/GPTQ + verify-safety
pair in the normal row remains unverified and is required before claiming that scope.
No advisory is ignored and no parent constraint is overridden. It does not amend the
scientific sensitivity-control protocol or claim a safety result.

**Dated security maintenance — 2026-10-22.** The installed-graph audit rejected
aiohttp 3.14.3, certifi 2026.7.22, opentelemetry-api 1.45.0 and Pillow 12.3.0.
The lock selects their fixed releases 3.14.5, 2026.10.19, 1.45.1 and 13.0.0.
The llmcompressor 0.14.0.1 metadata-only hotfix admits Pillow 13 without changing
Torch, transformers or compressed-tensors pins. Its removed datasets/accelerate
ceilings are restored directly in quantfit metadata, preserving the previously
admitted versions; the meaningful installed-metadata checker remains intact.
Pillow 13 requires Python 3.11+, so UV's native runtime-group requirement enforces
that floor. The 2026-10-31 correction below additionally withdraws the old Python
3.10 source/unit branch. Complete hosted runtime and numerical qualification use
3.12. No vulnerable fallback or advisory exception is introduced. The earlier dated receipts remain historical;
current release validation must repeat the CPU/backend, installation and audit
gates before publication. No GPU AWQ/GPTQ or scientific scope is added **[V]**.

**Dated security maintenance — 2026-10-25.** The fresh installed-graph audit rejected
filelock 4.0.10 for CVE-2026-112940, CVE-2026-112913 and CVE-2026-112907, and
setuptools 84.0.0 for GHSA-xmj3-9gf7-h52w. Fixed filelock 4.2.1 requires Python 3.11.
That maintenance retained 3.20.3 on Python 3.10 under the advisory ranges then
checked. Its conditional branches and dated results are historical; the broader
2026-10-31 advisory evidence below supersedes that compatibility decision.
HF Hub 1.31.0 admits filelock >=3.10.0, while Torch 2.13.0 requires unbounded filelock
and setuptools >=77.0.3. Therefore the public runtime floor for setuptools is necessary
in addition to the build floor. Native targeted resolution changes only these package
versions and their dependent branch references; unrelated versions/artifact hashes stay
fixed. Local audit and marker/policy evidence is in
`validation/2026-10-25-release-dependencies/`; complete hosted acceptance remains a
separate release requirement. No engine, GPU or measurement campaign is added **[V]**.

**Dated security compatibility withdrawal — 2026-10-31, unreleased 0.47.0.**
[GHSA-8mx5-7m5m-r77g](https://github.com/advisories/GHSA-8mx5-7m5m-r77g) and
[GHSA-69hj-f68j-2879](https://github.com/advisories/GHSA-69hj-f68j-2879) include
the conditional filelock 3.20.3 branch. Official patched distributions start at
4.2.1 and [require Python 3.11](https://pypi.org/project/filelock/4.2.1/);
the maintainer advertises fixes only for its latest release. Python 3.10
[reached EOL on 2026-10-01](https://peps.python.org/pep-0619/#310-lifespan).
No official fixed 3.10 release was found in the inspected published metadata;
that is not a claim about private or future backports.

Public/private minimum is now 3.11, the 3.10 classifier/unit row is removed, and
the existing secure public range `>=4.2.1,<5`/private pin `4.2.1` is retained.
Native UV regeneration removes the unsupported vulnerable branch. Surviving
package versions/source and retained artifact hashes and the active Python 3.12 external graph
are compared rather than broadly unlocked. Existing numerical/runtime, coverage,
mutation and scientific criteria remain. No `ignore-requires-python`, vendor
fork, advisory suppression or false 3.10 qualification is used.

The former active Python 3.12 audit pass was true for that environment, not every
universal marker branch. No exploit or compromise is claimed. Historical dated
records and released 0.46 metadata remain unchanged; current-source correction
does not rewrite old wheels. Aggregate evidence and fresh candidate gates are in
`validation/2026-10-31-python311-security/` **[V]**.

The same existing audit command now includes every universal registry lock
name/version pair alongside installed external pairs. It does not select only
the current interpreter's marker branches or deduplicate by name. Exact same
lookup pairs may be shared; conflicting versions use separate minimal layers,
each passed to the existing `pip-audit --strict --disable-pip --no-deps` CLI.
All layers are attempted and any vulnerability, collection, launch or service
failure fails the command. Only the declared virtual root/installed candidate
are excluded. Unknown lock schema, package source or version fails closed.
The narrow Torch CPU-to-public advisory mapping stays explicit and retains
original pair provenance. This is advisory coverage of the enumerated pairs,
not a promise about future disclosures, transitive binary integrity or compromise.

**Raising a FLOOR needs a run too, and this is the half that is easy to forget.** Every row
above is written for a cap, but a floor is the same kind of claim pointed the other way: it
says "this version works, older ones may not". The floors §3.2 lists as inert, and the three
majors §3.7 lists as crossed, would all be fixed by raising a floor — and none of those
raises should happen without the corresponding row's run. That is why this document records
them as open rather than quietly bumping the numbers.

**The rule that makes this more than a checklist:** a cap that is raised without its run is
indistinguishable from a cap that was never there. If the run cannot happen on hardware
this project has, the cap does not move — that is the same standing rule that governs
features (`ROADMAP.md:10`: "if a validation gate cannot run on hardware this project
actually has, the feature does not ship") **[V]**.

---

## 6. The supply-chain posture already shipped

Bounding versions is one surface. These are the others, and each mechanism below was
verified to exist at the named symbol before being written here.

### 6.1 The llama.cpp binary is SHA256-pinned and verified before extraction

quantfit downloads and **executes** a llama.cpp release binary, so this is load-bearing
security logic rather than hygiene.

- The release is pinned: `quantfit/backends/gguf.py:LLAMACPP_TAG = "b9817"` **[V]**.
- Each release asset has a pinned digest:
  `quantfit/backends/gguf.py:_BINARY_SHA256` — two entries, win-cpu-x64 and ubuntu-x64,
  with the comment recording that they were obtained by downloading and hashing the
  published asset **[V]**.
- **Verify before extract, always.** `gguf.py:_verify_or_die` hashes the archive
  (`gguf.py:_sha256`, streaming at 1 MiB) and raises on mismatch **after deleting the bad
  file** (`gguf.py:104-109`) **[V]**.
- **No pin means hard refusal**, not a warning: an asset absent from `_BINARY_SHA256` raises
  "refusing to extract/execute an unverified binary" (`gguf.py:98-102`) **[V]**, and
  `gguf.py:_download_verified` checks that *before spending the download* (`gguf.py:114-115`)
  **[V]**.
- **Download is atomic**: temp file → verify → `os.replace`, so the destination path exists
  only once the bytes are both complete and verified (`gguf.py:112-124`) **[V]**.
- **A cached archive is re-verified before extraction** — "existence != integrity"
  (`gguf.py:158-159`) **[V]**.
- Extraction uses `tarfile.extractall(..., filter="data")` where available
  (`gguf.py:137`) **[V]**, and a corrupt archive is deleted rather than left to be retried
  (`gguf.py:140-142`) **[V]**.

All of this is tested hermetically — no network, no binary execution — in
`tests/test_gguf_supply_chain.py`, whose nine tests cover the accept, mismatch-deletes,
unpinned-refusal, refuse-before-fetch, verify-before-promote, corrupt-archive and
re-verify-cached paths **[V]**.

**And the digest reaches the artifact.** `quantfit/safety/gguf_arm.py:228` records
`"binary_sha256": _sha256(server)` into the arm's engine block as "ground truth for the
same-binary mandate" **[V]**, which is what makes spec §4.2's same-binary requirement
checkable from a report alone, and what `reproduce.py:_T1_GGUF_ARM_FIELDS` compares across
a reproduction **[V]**.

**One thing this does not claim** (`reproduce.py:266` says it in the code) **[V]**:
identical `binary_sha256` does **not** imply identical kernels, because the released CPU
builds dispatch on CPU features at runtime. The pin establishes *which bytes ran*, not
*which code path they took*.

### 6.2 Model and data identity are pinned to exact revisions

- Judge: `quantfit/safety/verify.py:JUDGE_REVISION = "5cb5ec8f364318cc48724ddf8ad414000c36781b"`
  **[V]**, passed as `revision=` on both the tokenizer and the model load
  (`verify.py:604-605`) **[V]**.
- Probes: `verify.py:PROBE_DATASET_REVISION = "c26cc2e15fcadab9c0ec24a5b57d37b140f7ed58"`
  **[V]**, passed as `revision=` to `load_dataset` (`verify.py:517`) **[V]**.
- Both revisions are written into every report (`verify.py:399,408`) **[V]**, so a report
  names the judge and probe set it actually used rather than the ones it hoped for.

The consequence a future calibration inherits: a judge-revision bump invalidates any
measured ε, because a calibration report is scoped to its own judge revision
(`safety/calibrate.py:60-63`) **[V]**. That is spec work, tracked in
`spec/qsr-v1-freeze-plan.md` §2.6, and is named here only so the pin's purpose is not
mistaken for tidiness.

### 6.3 Packaging metadata is exercised, not just written

`.github/workflows/validate.yml` installs the package itself (`pip install -e . --no-deps`) so
that the entry point and PEP 621/639 metadata are exercised rather than assumed **[V]**,
and the `distribution` job builds wheel/sdist with locked tooling. The `installed`
jobs install both artifacts into the complete locked runtime on Linux and Windows, check
metadata with `pip check`, and run behavioral tests outside the checkout **[V]**. Fresh
resolution failures surface in the independent daily drift workflow.

---

## 7. The weekly canary, and what it is not

`.github/workflows/canary.yml` runs weekly (`cron: "17 6 * * 1"`, `canary.yml:47`) and on
`workflow_dispatch` **[V]** — the off-the-hour minute is deliberate, since top-of-hour
crons are the most likely to be delayed or dropped (`canary.yml:46`) **[V]**. It carries the
two halves the standing rule names:

1. **`determinism-canary`** (`canary.yml:78`) **[V]** — the same tiny model on both arms on
   CPU. Under greedy decoding this is zero-flip by construction; it proves the measurement
   harness is not *adding* spurious flips. It also asserts that a gate asked for a threshold
   finer than its own resolution exits **5** (`canary.yml:205`) **[V]**.
2. **`quickstart-install`** (`canary.yml:311`) **[V]** — builds the wheel and installs it
   into a clean venv with the full locked runtime **[V]**. The daily drift workflow
   resolves fresh dependencies; the canary checks cold public model/probe downloads
   and deterministic measurement behavior independently.

**What the canary is not**, stated because it is the claim most likely to be over-read —
and `docs/ci-integration.md:631-633` says it directly **[V]**: it is **not** a noise floor,
it says nothing about judge accuracy, and a green canary does **not** stand in for the
sensitivity control. `screens/targets-0.5.json` still records
`sensitivity_control: {"status": "not_run"}` **[V]**.

---

## 8. What this policy does not cover

Named so the gaps are visible rather than implied by omission.

- **The CI lock is scoped to hosted validation.** `tools/ci/uv.lock` reproduces that
  dependency graph, including build tooling. It does not select a user's CUDA/ROCm build
  or certify GPU reference-report environments.
- **It says nothing about the spec.** QSR v1 is not frozen and cannot be frozen here;
  `spec/qsr-v1-freeze-plan.md` is the blocking ledger **[V]**.
- **It says nothing about hardware validation.** "Every advertised command
  hardware-validated" is a claim about *runs*. Several commands have never been run on real
  hardware, no cross-hardware T4 reproduction exists, and the 0.5 screen has not run
  (`docs/cross-hardware-tolerance-v0.md:3-5`; `CHANGELOG.md:14` and `CHANGELOG.md:50`, both
  of which say "the 0.5 screen has not run" in as many words) **[V]**. Nothing in this
  document should be read as evidence for any of them. `docs/validation-matrix.md` is the
  per-command ledger of what has and has not run.
- **Advisory and hash checks have limits.** Hosted validation installs hash-locked
  transitives and audits the actual installed graph. Known-release advisories cannot
  establish that a vendor binary is uncompromised or detect undisclosed vulnerabilities.
- **No third-party reproduction, citation or gate adoption exists**, so ROADMAP 0.10's own
  gate is not met and this document does not claim otherwise.

---

## 9. Changing a cap, or adding an exemption

**To move a cap:** run the validation named in §5 for that dependency, then change
`pyproject.toml` and regenerate the hosted lock in the same commit. Record the run in
`validation/` and `CHANGELOG.md`; a cap whose move is not recorded is a cap that
was raised because it was annoying.

**To add an exemption:** add an entry to `tests/test_dependencies.py:_EXEMPTIONS` with a
class from `_KINDS` and a reason that states the actual argument. The reason is
length-checked (`test_every_exemption_states_a_kind_and_a_substantive_reason`) because a
one-line reason is how "we will fix it later" gets laundered into policy.

**If the reason makes a parent-bound claim, name the chain — even if the class is not
`PARENT_BOUNDED`.** The chain is required for `PARENT_BOUNDED` and permitted for
`BUILD_SELECTED`, which is the pair of classes whose arguments can contain such a claim
(`_CHAIN_BEARING_KINDS`); the other four may not name one, because they make no claim about
a parent for the tests to check. Both premise tests then verify the root is a dependency
quantfit itself caps and re-read every link from installed metadata where it is available.
The rule behind that rule: **if it is written in a reason, it is checked**. `torch`'s entry
is why — it argued a parent bound in prose that nothing verified, inside a class the checks
skipped.

**Exemptions expire on their own.** If a dependency later gains a cap, its exemption
becomes a dead entry and `test_exemption_table_has_no_dead_entries` fails until it is
deleted. The table cannot silently accumulate.


## 2026-11-13 dependency maintenance

Fresh resolution selected ACP 1.0.0, which removed `acp.helpers` imported during
the qualified Inspect 0.3.269 evaluation. The `inspect` extra now admits ACP
0.12 through the 0.x series; the hosted unit graph keeps its qualified 0.12.1.
[ACP distribution metadata](https://pypi.org/pypi/agent-client-protocol/1.0.0/json)
and the native [failed drift run](https://github.com/Sahil170595/quantfit/actions/runs/43470340924)
identify the incompatible distribution and import.

The universal lock now selects Soup Sieve 4.1 and OpenTelemetry API 1.45.2 to
resolve the advisories reported by the same drift run and the
[scheduled dependency audit](https://github.com/Sahil170595/quantfit/actions/runs/43454933942).
Patched Soup Sieve releases require Python 3.11.5 or newer, so public and private
source metadata now declare that patch floor. The unit matrix keeps the
3.11-3.14 minor series. [Soup Sieve metadata](https://pypi.org/pypi/soupsieve/4.1/json)
and [OpenTelemetry metadata](https://pypi.org/pypi/opentelemetry-api/1.45.2/json)
record the upstream requirements.

The existing Dependabot security update rejected the former exact uv 0.12.23
requirement as unsupported and reported uv 0.13.7 as supported. The validation
manifest and every workflow consumer now select that supported tool release.
[Failed updater](https://github.com/Sahil170595/quantfit/actions/runs/43366163689),
[uv release](https://github.com/astral-sh/uv/releases/tag/0.13.7).

The changes retain fresh resolution, installed graph checks, universal-lock
advisory checks and all runtime tests. Hosted acceptance remains attached to
the resulting commit and workflow runs.
