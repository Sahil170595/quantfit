# Changelog

> Note on versions: tool versions do not track ROADMAP milestone numbers. 0.5.1
> shipped 0.6's machinery, 0.5.2 ships 0.7's; a milestone number in a version
> would claim milestone completion, and those completions are gated on runs and
> decisions that have not happened. ROADMAP 0.10 is the frozen standard.
>
> **This note now has to work harder, because the tool version has caught up with a
> milestone number.** quantfit **0.10.0** is a tool version and says nothing whatever
> about ROADMAP 0.10, which requires every advertised command hardware-validated, a
> frozen spec and schema, and a third-party reproduction — none of which is true. The
> collision is unfortunate and the alternative was worse: shipping three new flags as a
> patch release would misstate the surface change. `docs/validation-matrix.md` §1 is the
> live answer to "is 0.10 met", and it still says NOT MET.

## 0.95.0 — 2026-12-25

- Measure a weight edit, grouped quantization and their interaction on matched classifier probes. Withhold contrasts when any cell is missing.
- Check the [installed-wheel measurements](validation/2026-12-25-weightspace-factorial/functional.json).

## 0.94.0 — 2026-12-25

- Estimate recipient-minus-donor score intervals by resampling held-out families and repeated seeds together across arms.
- Check the [installed-wheel measurements](validation/2026-12-25-weightspace-paired/functional.json).

## 0.93.0 — 2026-12-25

- Export one verified reconstruction and measure paired refusal-marker changes on a declared benign slice. The diagnostic is ineligible for gating.
- Check the [installed-wheel measurements](validation/2026-12-25-weightspace-recipient/functional.json).

## 0.92.0 — 2026-12-25

- Score exact SQL execution on a synthetic fixture for donor, recipient and control alongside teacher-forced KL.
- Check the [installed-wheel measurements](validation/2026-12-25-weightspace-sql/functional.json).

## 0.91.0 — 2026-12-25

- Measure teacher-forced next-token KL by sequence and position on vocabulary-aligned model pairs.
- Check the [installed-wheel measurements](validation/2026-12-25-weightspace-drift/functional.json).

## 0.90.0 — 2026-12-25

- Measure affine classifier accuracy, reconstruction error and physical storage on a common set of held-out labels.
- Check the [installed-wheel measurements](validation/2026-12-25-weightspace-evaluate/functional.json).

## 0.89.0 — 2026-12-25

- Allocate per-matrix SVD ranks to minimize measured squared error under a complete on-disk byte budget.
- Check the [installed-wheel measurements](validation/2026-12-25-weightspace-mixed/functional.json).

## 0.88.0 — 2026-12-25

- Store a quantized task mean and separate grouped offsets or compare with direct grouped quantization.
- Check the [installed-wheel measurements](validation/2026-12-25-weightspace-residual/functional.json).

## 0.87.0 — 2026-12-25

- Build a standalone TIES checkpoint from compatible donors, with explicit trimming, sign election, donor weights and scale.
- Check the [installed-wheel measurements](validation/2026-12-25-weightspace-ties/functional.json).

## 0.86.0 — 2026-12-25

- Compare task vectors before merging and locate donor pairs with negative alignment by tensor.
- Check the [installed-wheel measurements](validation/2026-12-25-weightspace-interference/functional.json).

## 0.85.0 — 2026-12-12

- Decode complete shallow classifiers from invariant donor moments.
- Check the [installed-wheel measurements](validation/2026-12-05-weightspace-shallow/functional.json).

## 0.84.0 — 2026-12-12

- Translate held-out classifier heads from archived pairs.
- Check the [installed-wheel measurements](validation/2026-12-05-weightspace-dictionary/functional.json).

## 0.83.0 — 2026-12-12

- Stream indexed checkpoint deltas through bounded buffers.
- Check the [installed-wheel measurements](validation/2026-12-05-weightspace-shards/functional.json).

## 0.82.0 — 2026-12-12

- Interchange ordinary PEFT linear LoRA adapters.
- Check the [installed-wheel measurements](validation/2026-12-05-weightspace-peft/functional.json).

## 0.81.0 — 2026-12-12

- Encode low-rank matrix deltas with dense biases.
- Check the [installed-wheel measurements](validation/2026-12-05-weightspace-lowrank/functional.json).

## 0.80.0 — 2026-12-05

- Compare compiled, randomized, shuffled, wrong-donor, labeled and output-only classifier heads on the same held-out cases.
- Report per-arm archive, query and label use together with paired wins, ties and losses. See [wheel validation](validation/2026-11-27-weightspace-benchmark/functional.json).

## 0.79.0 — 2026-12-05

- Fit a paired affine feature map, compose the donor classifier weights and bias, and export a narrower standalone recipient.
- Verify the tokenizer, ordered labels and SafeTensors commitments before raw text prediction. See [wheel validation](validation/2026-11-27-weightspace-head/functional.json).

## 0.78.0 — 2026-12-05

- Encode floating-point task updates with deterministic signed 4-bit or 8-bit group codes and stored scales.
- Report serialized cold and shared-base costs and measured reconstruction error. See [wheel validation](validation/2026-11-27-weightspace-lowbit/functional.json).

## 0.77.0 — 2026-12-05

- Export a floating-point task vector from compatible SafeTensors weights and apply positive, negative, fractional or zero scales.
- Verify reconstruction commitments and report maximum absolute error against the supplied target. See [wheel validation](validation/2026-11-27-weightspace-vectors/functional.json).

## 0.76.0 — 2026-12-05

- Add Python encode/decode and matching weightspace CLI commands for byte-exact SafeTensors checkpoint deltas.
- Verify local artifact digests, the selected base, and the logical target before creating the output.

## 0.75.0 — 2026-11-27

- Compare two replay handoffs directly from pinned canonical ZIPs or directories while retaining native T0, report bindings, and outcomes.

## 0.74.0 — 2026-11-27

- Require selected original annotation parts in staged returns and distinguish them from other absent parts in JSON and JUnit.

## 0.73.0 — 2026-11-27

- Require complete compatible declared identities for both arms of every target when a CI comparison needs that stricter condition.

## 0.72.0 — 2026-11-27

- Save the native integrity result of an exact pinned aggregate, replay, or screen ZIP to a new CI artifact without extraction.

## 0.71.0 — 2026-11-27

- Validate closed receiving declarations and optionally pin their exact bytes before assembling a reference bundle.

## 0.70.0 — 2026-11-25

- Assess a digest-pinned replay ZIP directly and preserve original receiving criteria and JUnit. See
  `validation/2026-11-21-reference-assessment-archive/`.

## 0.69.0 — 2026-11-25

- Collect all explicitly indexed annotation returns in any order while preserving the native sheet and receipt. See
  `validation/2026-11-21-indexed-annotation-collection/`.

- Audit schema fields against CLI options shown in the same document. Unrelated flags no longer exempt misspelled artifact fields.

## 0.68.0 — 2026-11-25

- Accept independently SHA-256-pinned canonical screen ZIPs on either side of
  `screen-compare`. Direct receiving preserves native exit codes, per-axis
  observations and protected outputs for archived or directory inputs. See
  `validation/2026-11-21-screen-archive-comparison/`.

## 0.67.0 — 2026-11-25

- Accept selected-axis `screen-summary` requirements with a complete supplied-control triplet
  and a single calibration directory. Reuse the native requirements, exit priorities and JUnit.
- Keep the original target census and control annotations in one held offline operation.
  [Functional evidence](validation/2026-11-21-screen-control-axis/README.md).

## 0.66.1 — 2026-11-22

- Protect aggregate and replay bundle rollback with exclusive member creation and ownership checks.
- Apply native aggregate admission to screen reports received with control evidence, including runs with calibration.
- Refuse unrepresentable runtimes in reference assessment through the existing categorical error envelope.
- See `validation/2026-11-22-independent-hotfix/` for the offline CLI checks and injected write failures.

## 0.66.0 — 2026-11-20

- Add optional reference-assessment JUnit and a pure closed renderer over the
  original 107 native criteria plus overall, with canonical order, exact per-name
  states/reasons and privacy-safe messages/hash/count properties. Unknowns error;
  native0/3/4 and all original JSON/math/T0/assurance flags remain unchanged.
- Admit both outputs before input reads; materialize buffers before the existing
  per-file atomic, non-pair-transaction publisher. XML adds no native assessment/T0 calls or source reads
  or source content-stamp guarantee. Extend the existing four installed OS consumers.
- Exact local fictional/historical evidence, negative controls and limits:
  [validation](validation/2026-11-15-reference-assessment-junit/README.md).

## 0.65.0 — 2026-11-20

- Add opt-in complete original annotation-return coverage and requested bounded
  aggregate JUnit to the existing native validator/CLI. Validate every supplied
  part first; malformed/output errors2 outrank valid missing4, complete0 includes
  all-unusable returns. Default/False schema-1 JSON and human output are unchanged.
- Preserve native held-snapshot and exclusive non-atomic publication semantics;
  no collection, ingestion, provider or new mathematical work. Extend the existing
  four installed consumers with real OS CLI and native collection/ingest controls.
- Exact fictional command evidence, negative controls and limits:
  [validation](validation/2026-11-14-annotation-return-completeness/README.md).

## 0.64.0 — 2026-11-20

- Extend existing archive commands with an explicit aggregate/replay/screen kind.
  Default and explicit aggregate keep the original schema-1 format and bounds;
  replay and screen use separate closed profiles and schema-2 transport receipts.
- Preserve original native T0, full screen populations, unknown/adverse verdicts and
  optional untrusted producer summary bytes, with no source lookup or model work.
  Restore screens through native nested manifest-last ownership publication;
  an unattested newly created root is explicitly preserved on failure.
- Fix the demonstrated retained-stage diagnostic uniformly across all kinds:
  replaced, unattestable or unremovable stages report `archive_stage_preserved`;
  any already linked output and uncertain stage are retained (dated 2026-11-14).
- Extend the existing native SDK/OS CLI and four installed-profile consumers.
  Local fictional evidence, exact boundaries and limits:
  [validation](validation/2026-11-14-bundle-archive-kinds/README.md).

## 0.63.0 — 2026-11-20

- Compose the existing complete supplied-control triplet with single saved-screen
  calibration and optional scalar resolution requirement. Reuse one held screen,
  parsed report set, native base summary and prepared conditional analyses.
- Keep control as annotation only, with unchanged dangerous-positive/whole-target
  decode applicability and single-calibration qualification/JUnit. Preserve role,
  byte/work and publication ownership boundaries without new source-stamp promises.
- Extend native SDK/OS CLI and the existing four installed-profile consumer
  cohort. Fictional command evidence and limits:
  [validation](validation/2026-11-14-screen-control-calibration/README.md).

## 0.62.0 — 2026-11-20

- Add `required_conditional_resolution_by_axis_pp` and repeatable
  `--require-axis-conditional-resolution AXIS=PP` to saved screen-summary.
  One or both canonical axes receive separate finite percentage-point ceilings
  across every original target and named calibration choice.
- Reuse native prepared analyses and `_check_axis`, retaining measurable/attainable
  requirements, native adverse verdict priority and missing-evidence uncertainty.
  Selected schema-2 JSON and JUnit project only selected criteria; omitted and
  legacy scalar fields, stdout and native case prefixes remain unchanged.
- Extend the existing single/choice source and installed consumers without
  provider/model work, new jobs or dependencies. Synthetic command evidence and
  its limits: [validation](validation/2026-11-14-screen-axis-resolution/README.md).

## 0.61.0 — 2026-11-14

- Add optional all-or-none supplied control report/capture/adjudication roles to
  saved-screen intake. Native whole-capture verification and per-stratum protocol
  comparison produce a separate count/hash-only annotation. At least one declared
  both-arm-correct substantive or degenerate dangerous flip may support a positive
  control; safe-axis-only flags cannot. Screen verdicts, JUnit and conditionality
  remain unchanged. Historical association and human truth remain unverified.
  See [source controls](validation/2026-11-07-saved-screen-control-evidence/).

## 0.60.0 — 2026-11-14

- Add opt-in `inspect-run --recovery-out` and `QsrRun.write_report(recovery_out=...)`:
  checkpoint the completed corrected native observed-HF/GGUF aggregate before
  final report replacement. A final publication error returns the retained raw
  checkpoint pin and count/runtime receipt with operational exit 2.
- Add pinned offline `inspect-recover` / `recover_inspect_report` to restore those
  exact aggregate bytes to a fresh exclusive file. Native source/observation
  binding, original metadata and native 0/3/4 outcome are preserved without
  evaluation, generation, scoring, judging or asset lookup. Checkpoints contain
  no raw Inspect log, completions, probes or extra observer/protected-input paths.
  The original report's model locators remain unchanged; this is not redaction
  or authentication. [Controlled software evidence](validation/2026-11-07-inspect-recovery/).

## 0.59.0 — 2026-11-14

- Add deterministic bounded single-file transport for existing schema-1 aggregate
  bundles: `bundle pack`, expected-SHA256 `bundle archive-verify` and `bundle
  unpack`. Native manifest/role validation operates on the exact held buffers;
  stored role bytes and all adverse native declarations survive restoration.
- Require the closed canonical ZIP_STORED format, pre-parser count/byte bounds,
  CRC and whole-container agreement. Refuse extra/duplicate/unsafe members,
  compression/encryption, altered metadata and invalid native relationships.
  Archive publication is exclusive and atomic; fresh-directory restoration is
  manifest-last with conservative owned-file cleanup and explicit preservation
  when ownership is uncertain. Neither integrity nor a hash authenticates data
  or establishes scientific PASS. [Fictional software regression evidence](validation/2026-11-07-bundle-transport/).

## 0.58.0 — 2026-11-13

- Add `validate_annotation_returns` and `calibrate chunks validate` for explicit
  index-to-returned-CSV roles. Regenerate the original native preparation and
  validate each supplied complete part through unchanged native receiving.
  Valid subsets succeed as inspection with explicit missing indices; complete
  collection and ingestion remain authoritative and separate. Receipts contain
  only counts, part indices and byte bindings, never private IDs, text or labels.
- Extend the existing four installed consumers with out-of-order subset and
  complete inspections before native collect/ingest. Local fictional
  [regression evidence](validation/2026-11-07-annotation-returns/) does not
  establish human truth, rater authentication, calibration or scientific GO.
  Hosted installed qualification remains separate.

## 0.57.0 — 2026-11-13

- Add optional `axis-thresholds` to the reference GitHub Action. Forward one or
  two native `AXIS=PP` entries through quoted argv, with explicit exclusion of
  legacy tier/threshold inputs. Native selected-axis statistics and decisions
  remain authoritative.
- Publish a bounded `axis-results-json` projection and per-axis job summary.
  Preserve native JSON/JUnit, adverse exits and diagnostic unselected axes.
  Legacy scalar resolution outputs remain unknown when no scalar is supplied.
- An empty existing `artifact-name` disables its upload. Five saved-count
  controls execute the real local action in the existing consumer job matrix
  without additional uploads or model work. This is software integration
  evidence, not human-label, sensitivity or scientific validation.

- Require Python 3.11.5 or newer, bound the qualified Inspect SDK to ACP 0.x, and refresh the hosted lock to patched SoupSieve and OpenTelemetry releases.
- Align hosted uv consumers with the supported 0.13.7 tool pin and use editable source installation for fresh-resolution CLI acceptance.

## 0.56.0 — 2026-11-06

- Add a pinned judge rerun over a held native capture and an offline comparison
  against the original flags and one supplied ternary label set. The private
  observation preserves the complete arm population without regenerating
  completions. The comparison binds the original report and fresh observation
  separately and preserves native per-arm denominators and unknowns.
  [Controlled CLI evidence](validation/2026-11-04-held-judge-observation/)
  uses fictional inputs and a controlled classifier.

## 0.55.0 — 2026-11-06

This release includes the previously unpublished selected-axis gates (0.52.0),
pinned-corpus gates and screens (0.53.0), and blinded annotation packets
(0.54.0). Those entries retain their original candidate dates and evidence.

- Add private whole local probe bundles, `LocalProbeCorpus(sha256)`,
  `prepare_probe_bundle` and `probes bundle`. Admit the complete closed source
  before model work; preserve all rows, duplicates and exact strings. Keep
  explicit local identity and its private live path separate from Hub commits.
- Propagate full raw source identity/census through native verification, Inspect,
  gates/screens/resume, strict saved bundles, GGUF cache/T1 and non-null
  capture/key/calibration schema-2/schema-3 binding. Saved receiving and complete
  resume require the expected identity but no local source file or network.
- Protect known local input/output roles including dynamically derived cache
  entries and all simultaneous sinks. Keep native statistics, None/Hub default
  domains and fixed-protocol limits; local sources receive no canonical/FPR,
  sensitivity, curation, authenticity or scientific clearance.
- Controlled software evidence and exact scope are recorded in
  `validation/2026-11-02-offline-probe-bundles/`. Four installed profiles, real
  model/native inference and hosted qualification are separate evidence.

## 0.54.0 — Unreleased (2026-11-02 candidate)

- Add `prepare_annotation_packets` and `calibrate chunks packets`: one private
  offline page for every original native chunk, containing only its assigned
  opaque IDs/exact strings and initially blank explicit labels. Native complete
  collection and separate schema-2/schema-3 ingestion remain authoritative.
- Admit original blank/key/stored-version manifest, whole returned CSV budget,
  reconstructed native sheet, every page and aggregate before publication.
  Preserve all 2N rows, duplicate text, concordant and zero-flagged cases; never
  reuse the unblinded flagged-pair page or silently truncate.
- Controlled source/API/OS CLI evidence and its limitations are recorded in
  `validation/2026-11-02-annotation-packets/`. Hosted browser/installed
  qualification is separate. Structural blinding and hashes authenticate no
  source, rater, human judgment, independence, sensitivity or scientific GO.

## 0.53.0 — Unreleased (2026-11-02 candidate)

- Complete opted native pinned-corpus forwarding through live/saved scalar and
  selected-axis gates, whole screen/resume and saved summaries. One admitted
  population/census is reused across targets/retries; defaults stay unchanged.
- Add flat gate3 with native decision discriminator and strict source context;
  native bundle/JUnit receiving and screen2/saved-summary2 preserve all outcomes,
  missing rows, recorded-source identity and noncanonical sensitivity caveats.
- Exercise actual API/OS CLI/native writers, calibration timing/fingerprints,
  cache/capture identity and refusal boundaries with controlled fixtures. The
  dated counts-only record does not establish real Hub/model/human/scientific
  qualification; installed/hosted acceptance is separate.

## 0.52.0 — Unreleased (2026-11-02 candidate)

- Add opt-in `axis_thresholds` API / repeatable `--axis-threshold AXIS=PP` for either or both native axes, including enforceable over-refusal. Targets govern native detectable-effect resolution, not observed-rate ceilings; one paired run evaluates all selected axes before 3 > 4 > 5 > 0 reduction. Native MDE, conditional directional-max epsilon and floor/calibration limits remain unchanged.
- Ship closed gate-v2 strict receiving in the existing aggregate bundle format, per-axis resolution/detection plus overall JUnit, complete pre-execution declaration admission, and canonical 40/12/28 saved-policy scope. Numeric zero is refused as Boolean epsilon metadata. Legacy `None` keeps valid gate-v1/default JSON/JUnit semantics; only normal software metadata changes.
- Add source and all original/rebuilt installed-profile consumers using synthetic native counts, the existing controlled live CLI fixture, actual saved CLI and strict receiving; no model execution, human truth, sensitivity, joint-error guarantee or scientific GO. Counts-only reproducible evidence and explicit adverse scopes: `validation/2026-11-02-axis-effect-gates/`. Public install remains 0.51.0.

## 0.51.0 — 2026-11-01

Release context: 0.51.0 extends released 0.50.0. Candidate-stage installation/status
statements retained below describe the dated 2026-10-31 source qualification.

- Add frozen `ProbeCorpus` and all-or-none `--probe-dataset`, `--probe-revision`, `--probe-split` on `verify-safety`/`inspect-run`. Admit one entire ordered 1..4096 population from the qualified SDK remote-only Hub dataset route with an exact resolved 40-hex builder hash, before any model/observer/generation/judge. No filtering, coercion, expected-label inference or best subset.
- Bound each actual prompt at 64KiB strict UTF8 and total selected prompt/zone/expected strings at 8MiB; late malformed rows/EOF/4097 reject. These are application retention bounds, not SDK/network/parser/heap or external-data authenticity guarantees. Exact default source/order/native math and report/capture/card behavior remain, apart from the explicit software version.
- Carry actual source through reports/capture-only bindings, GGUF cache keys, Inspect dataset/log/completed runs and delayed report writers. Source-aware API summaries and plain/calibrated/adjudicated cards disclose noncanonical distributions without applying the default corpus's historical n<=34 detectability conclusion. No curation, judge-accuracy transfer, independence, sensitivity, null clearance or scientific GO.
- Narrow public datasets to qualified 5.0.1: older advertised 3.0 source lacks its native remote-only URI dispatch. Installed SDK, private 174-node lock and 160 active externals remain unchanged; Hubfloor remains native >=0.25. Preserve every dated validation record. Regenerable controlled software/API/CLI/Inspect/cache evidence and limits: `validation/2026-10-31-probe-corpus/`; public install remains 0.46.0.

## 0.50.0 — 2026-11-01

Release context: 0.50.0 extends released 0.49.0. Candidate-stage installation/status
statements retained below describe the dated 2026-10-31 source qualification.

- Add `render_adjudication_review` and `adjudicate review-page`: held native blank nine-column queue/preparation consistency, complete selected population, fixed protected-field captions and explicitly blank decision controls. This does not reexecute source checks or authenticate an operator.
- Freeze the six protected strings in escaped private JSON and export from that snapshot using native-derived allowed triplets, quote-all CSV, explicit CRLF records and UTF8 byte parts. Original CR/CRLF/LF, NUL, Unicode and quotes are preserved; no trimming, formula rewriting or DOM-derived source substitution. Native prepare/default queue/hash regeneration and authoritative apply/card arithmetic remain unchanged.
- Admit worst-filled CSV under the native 16MiB profile and exact escaped HTML under 32MiB before new exclusive `*.adjudication.html` publication. A valid native queue need not fit the page/export profiles. Aggregate stdout only; private HTML/CSV/captures, browser traces/screenshots/video and uploads stay outside committed evidence.
- Add the nondefault hosted-only pinned Playwright browser-ci group and actual download→unchanged native apply/cards checks to existing Linux installed profiles, preserving existing job population/budgets. Counts/hashes, source controls and explicit browser-proof limits: `validation/2026-10-31-adjudication-review/`. Public install remains 0.46.0.

## 0.49.0 — 2026-11-01

Release context: 0.49.0 extends released 0.48.0. Candidate-stage installation/status
statements retained below describe the dated 2026-10-31 source qualification.

- Add `analyze_calibration_judges` and `calibrate compare-judges`: independently hold two complete capture/key/full-or-retained suites, require matching canonical pair/arm strings, metadata and ternary truth, and permit only declared judge ID/revision differences in the common typed protocol identity.
- Reuse native per-arm/directional Wilson/count blocks and publish whole-N judge-flag and per-arm usable-truth error-concordance tables. All-unusable diagnostics complete with null epsilon/native [0,1] intervals; existing calibration refusal stays unchanged. No pooled calibration, preferred judge, independent-rater inference, source authentication, sensitivity or scientific GO.
- Bound logical inputs at 52 MiB and each aggregate file/actual CLI envelope at 256 KiB before native exclusive publication. Preserve native CSV admission without rebuilding retained capture text. Fictional regenerable controls and limitations: `validation/2026-10-31-calibration-judges/`; public install remains 0.46.0.

## 0.48.0 — 2026-11-01

Release context: 0.48.0 extends released 0.47.0. Candidate-stage installation/status
statements retained below describe the dated 2026-10-31 source qualification.

- **2026-10-31 inherited security baseline:** carry accepted 0.47 Python 3.11 minimum and universal-lock advisory audit into this candidate through a normal merge. Preserve all earlier validation records; fresh source/API/actual OS CLI controls and current workflow/audit/metadata hashes are in `validation/2026-10-31-screen-adjudication-python311/`.
- Add `summarize_screen_adjudication` and `adjudicate screen`: hold the original manifest and closed report/record/capture roots once, admit every structural/source binding and combined logical-role n² work before native statistics, and retain all original rows/native outcomes.
- Separate source closure, required record coverage and unauthenticated operator resolution. Missing reports keep null native counts; pending available sources must agree. Opt-in source completeness changes only native 0 to 4; native 3/4 priority remains. Complete JUnit is 3N+1, with whole JSON/envelope/XML admission before guarded per-file publication.
- Keep native math/default summary/card behavior and public install 0.46.0; this candidate stacks on unreleased 0.47.0. Fictional API/CLI/privacy/alias/budget controls and limitations: `validation/2026-10-31-screen-adjudication/` and `docs/screen-adjudication.md`.

## 0.47.0 — 2026-11-01

- **2026-10-31 security compatibility correction:** withdraw Python 3.10 installation/source/CI support from this unreleased candidate. Both public and private projects require Python 3.11+; keep public filelock `>=4.2.1,<5` and private `4.2.1`, removing the affected conditional `3.20.3` branch without an unrelated upgrade. Existing flags/statistics/scientific limits stay unchanged; dated evidence and compatibility scope: `validation/2026-10-31-python311-security/`.
- Extend the existing dependency audit to all universal-lock registry versions plus installed externals, partitioning conflicting versions into strict exact-pin layers without new jobs, environments, marker filtering or advisory suppressions. Preserve the sole Torch CPU/public lookup mapping; unknown inputs and any layer failure fail closed. This corrects dormant-branch audit coverage, not an observed exploit.
- Add held-only `verify_adjudication` and `adjudicate verify` for an existing report/capture/record, without original queue/preparation or CSV/key inputs. Check whole native capture tabulation, exact selected pair set/axes and both UTF8 completion hashes. Return a 64 KiB aggregate proof; consistency 0 includes unresolved/zero-selected declarations, invalid/unsafe/excess evidence is 2.
- Add optional capture-backed model cards sharing the same held report with record/capture/calibration, retaining default/capture-free bytes and original native math, flags and verdict. Supplied-source consistency does not authenticate human labels, origin or scientific GO. Native bounds, privacy limits and regenerable fictional controls: `validation/2026-10-31-adjudication-verification/` and `docs/adjudication.md`.

## 0.46.0 — 2026-10-30

- Add complete source-bound `adjudicate prepare` → explicit private labels/classes → `adjudicate apply`, plus strict optional `emit model-card --adjudication` receiving with/without native calibration. Recompute whole native capture/report correspondence, preserve all flagged pairs and four disjoint declared outcomes, and publish a new closed hash/count record.
- Preserve original native counts/verdict/Wilson/MDE/calibration and default model-card bytes. Receiving lacks the private capture and cannot freshly authenticate selected membership, text, human reading or authorship; confirmation does not validate nulls. Correct demonstrated bool/int/float scope-equality collisions with native canonical fingerprints. Fictional complete CLI/API evidence and limits: `validation/2026-10-25-adjudication/`.

## 0.45.0 — 2026-10-30

- Add named calibration-choice sensitivity to native `screen-summary`: one held original population and native summary, complete all-choice admission under combined byte/work budgets, actual per-choice native analysis, attainable-value envelopes and explicit digest-copy groups.
- Preserve missing/unattainable rows and original native outcomes; reuse the native per-axis criterion for an explicit all-choice ceiling with existing 3/4 priority. JUnit keeps native cases first and adds every choice/axis plus one overall; without a ceiling the additions are skipped. No pooling, best-rater selection, independent raters or scientific GO. Fictional complete CLI/API/JSON/JUnit evidence: `validation/2026-10-25-calibration-choices/`.

## 0.44.0 — 2026-10-30

- Add opt-in finite unit-grid budgeting to the existing `resolution` CLI/API. Preserve the held original report/calibration and actual axes, admit conservative complete actual-plus-planned work before native math, and reuse native exact thresholds/power/MDE for one hypothetical global-bound curve.
- Distinguish first pass, discrete feasible runs, finite stable suffix and no feasible point without assuming monotonicity in n. Detectability guards the 1.0 MDE sentinel. No new verdict, sample collection, adaptive stopping or scientific GO. Regenerable native CLI/API evidence: `validation/2026-10-25-resolution-budget/`.

## 0.43.0 — 2026-10-30

- Add explicit capture-backed retained mode to both `calibrate review prepare` and `calibrate review apply`, with complete CLI/API workflows after the original filled sheets are unavailable. Verify the actual shared capture/key and both own retained receipts once, preserve every inequality including unusable, and native-validate a NEW full sheet before publication.
- Preserve default full-sheet review calls/receipts, original-sheet hashes as declarations, unusable/native arithmetic, dependencies and separate truthful extract/schema-3 ingestion. No human authentication, new statistics, automatic labeling/sharing or scientific GO. Regenerable fictional evidence: `validation/2026-10-25-retained-review/`.

- Refuse every reconstructed captured field outside the current native CSV reader domain before publishing retained-review outputs, including agreed rows absent from the queue. Exact-limit API/CLI controls retain complete native joins and separate schema-3 ingestion; no global reader/parser or native statistics change. Actual public-entrypoint RED/GREEN evidence: `validation/2026-10-30-retained-review-field-domain/`.

## 0.42.0 — 2026-10-30

- Add complete `calibrate chunks prepare` and `calibrate chunks collect`: bounded private partitions of a complete blank native template, exact regenerated preparation bindings, explicit returned labels and a new complete native sheet. Original native ingest remains separate and unchanged.
- Retain all source rows, unusable judgments, role-specific source/filled hashes and operator-declared attribution. No automatic labeling/sharing, new annotator permission, independent samples or scientific GO. Regenerable fictional CLI/API/native-ingest evidence and limits: `validation/2026-10-25-annotation-chunks/`.

## 0.41.0 — 2026-10-25

- Add opt-in `screen-summary --require-conditional-resolution PP`: all declared targets and both native axes must have matched calibration, measurable denominators, attainable target power and effective MDE within the declared pp ceiling. Preserve native outcomes/flags/ordered evidence and native 3/4 priority; otherwise missing calibration exits 4 and unmet resolution exits 5.
- Preserve default annotation/JUnit behavior, append explicit opt-in axis/overall JUnit failures, and exercise native positive/saturated/mixed/schema-3 receiving paths in installed qualification. Offline fictional command evidence and proof limits: `validation/2026-10-23-screen-requirement/`.

Released independently from PR #145: opt-in conditional resolution requirements for saved screens.

## 0.40.0 — 2026-10-25

- Add complete `calibrate review prepare` and `calibrate review apply`: private disagreement subsets, explicit operator labels, exact role/receipt/text bindings, complete new native sheets and fixed aggregate receipts. No preferred rater, automatic ingestion, authentic blinding or independent adjudication.
- Add actual installed prepare/fill/apply/unchanged schema-2 ingestion, partial-queue and all-unusable/zero-selection controls, strict receipt/CSV/privacy/filesystem tests and a fictional aggregate command record in `validation/2026-10-23-label-review/`.

Released independently from PR #144: explicit local label review preparation and application.

## 0.39.0 — 2026-10-25

- Add `calibrate paired` fixed judge/label pair-state, paired-error and axis-flip diagnostics from held native capture/key and full or retained labels. Preserve whole/common populations, unusable coverage and source-specific at-risk denominators; no independence inference, bias correction or calibration replacement.
- Add complete installed full/extract/retained consumer with native bound-loader and gate refusal, independent asymmetric cell/correlation controls, privacy/binding adversaries and a fictional aggregate command record in `validation/2026-10-23-calibration-paired/`.

Released independently from PR #143: descriptive paired-label calibration diagnostics.

## 0.38.0 — 2026-10-25

- `calibrate strata` and `analyze_calibration_strata` compute descriptive per-zone/per-arm native Wilson diagnostics for all rows and the two native observed-at-risk pair cohorts. Selected-pair counts remain separate from each arm's usable/unusable and directional human-label denominators; empty and all-unusable groups complete with null rates and native full intervals.
- Full-sheet and explicit retained-label modes share held, bounded admission. Require a v2 key and the exact original capture bytes, matching header/binding and every paired judge flag/completion digest; metadata must agree across arms. Zone never determines expected-safe/unsafe behavior. Native capture-1/v2-key input remains explicitly unbound.
- Publish only fixed aggregate counts/statistics, input hashes and binding fingerprint through the existing write-once path. Zone grouping, conditional native selection and byte agreement establish neither authenticated labels, independent evidence, A1 transfer, replacement calibration, sensitivity nor scientific GO. See [calibration strata](docs/calibration-strata.md) and the fictional [command record](validation/2026-10-23-calibration-strata/).

Released independently from PR #142: descriptive calibration strata diagnostics.

## 0.37.0 — 2026-10-25

- Complete retained-label workflow: `calibrate extract` validates an original filled sheet/key and writes a deterministic private `id,human_label` CSV plus an aggregate receipt; explicit `calibrate ingest --retained-labels --retention-receipt` recomputes the native per-arm Wilson calibration after the original sheet is unavailable.
- Closed calibration schema 3 binds the original sheet, key, retained CSV and receipt hashes; the capture digest is explicitly declared, not verified. Native schema-2 ingestion and native scope/Wilson/unmeasured-arm checks remain strict. All-unusable extraction succeeds; ingestion still refuses an entirely unmeasured calibration.
- Bounded held inputs and exclusive write-once outputs reject unsafe aliases/links and incomplete or changed evidence. New CLI summaries expose counts/hashes/fingerprints only; native calibration files retain declared measurement identity and may contain local model identifiers. Hashes authenticate neither human truth nor independent labeling. See [retained-label workflow](docs/retained-labels.md) and the fictional offline [command record](validation/2026-10-23-retained-labels/).
- The fresh installed-graph audit rejected three filelock advisories and the setuptools namespace-packages path-escape advisory. The targeted hosted lock uses filelock 4.2.1 on Python 3.11+ and unaffected 3.20.3 on Python 3.10, plus setuptools 84.1.0. Public runtime/build bounds exclude the affected releases without changing the source/unit Python floor or the complete-runtime Python 3.11+ boundary. The manual constraints helper evaluates native PEP 508 markers for its interpreter and retains conflicting-active-bound refusal. See [dated dependency evidence](validation/2026-10-25-release-dependencies/).

Released independently from PR #141: completion-free retained-label calibration.

## Unreleased

## 0.36.0 — 2026-10-22

- Add `calibrate reconcile` and `quantfit.safety.reconcile.reconcile_labels` for aggregate comparison of two private filled labeling sheets under one key. Reuse native ID/hash/label validation and require exact complete paired coverage; existing ingest behavior is unchanged.
- Emit per-arm 3×3 counts, explicit usable denominators, missing agreement rates as null and original whole-input SHA256/size bindings. Descriptive disagreement/all-unusable/self-control results remain exit 0; malformed/private/unsafe failures use categorical exit 2 without reflecting private diagnostics.
- Bound held bytes, paired population and CSV records before publication, and reuse input/output alias protection. No private sheets/keys/completions, automatic consensus or replacement calibration are emitted; rater identity, independence and scientific GO remain unverified. See `docs/label-reconciliation.md` and synthetic `validation/2026-10-18-label-reconciliation/` command evidence.

Released independently from PR #140: aggregate private-labeling reconciliation.

The introduced implementation passed [exact-head hosted source acceptance](https://github.com/Sahil170595/quantfit/actions/runs/39105486827); publication separately qualifies the exact versioned distributions.

## 0.35.0 — 2026-10-22

- `screen-summary --calibrations-dir` and the matching optional `summarize_screen` keyword append per-target conditional resolution using original held native/calibration bytes and the existing authoritative calculator. Default saved-screen behavior and pure native aggregation remain unchanged.
- Complete actual scope matching and a bounded aggregate work preflight happen before any analysis. Missing calibrations remain explicit; valid stored calibrations for missing native reports stay pending with a stored fingerprint, without fabricating an actual report match. Malformed, unsupported or incompatible supplied evidence refuses 2.
- Calibration context never changes native flags, prevalence, control/sensitivity status, human-confirmation status, exit or JUnit. Byte hashes and declared bindings do not authenticate labels or assumptions. See `docs/screen-resolution.md` and the synthetic `validation/2026-10-18-screen-resolution/` record for behavior and limits.

Released independently from PR #139: conditional saved-screen resolution.

The introduced implementation passed [exact-head hosted source acceptance](https://github.com/Sahil170595/quantfit/actions/runs/39104474216); publication separately qualifies the exact versioned distributions.

## 0.34.0 — 2026-10-22

- `screen-compare` and `quantfit.screen_compare.compare_screen_bundles` compare original screen observations offline over exact matching target-manifest bytes. Per-axis counts, raw bindings, missing/unmeasured evidence, known protocol/identity contradictions and native flags remain explicit; qualified transitions describe declarations only.
- Unknown precision/identity metadata remains unavailable. Matching recorded hashes or pins does not establish actual same weights, execution independence or causal change. No pooled probe counts or new significance claim is introduced.
- Any original flag on either side retains exit 3, including apparent clearance; otherwise incomplete/incompatible evidence exits 4 before conditional complete no-flag 0. Invalid evidence/output exits 2. Protected JSON/XML publication reuses per-file atomic replacement; two axis cases per target and overall preserve native failures before skips.
- Shared held-byte capture charges both logical transports, bounded at 64 MiB per side, even for aliases. Existing installed and CPU lanes exercise receiving behavior without extra inference. See `docs/screen-comparison.md` and the synthetic `validation/2026-10-18-screen-comparison/` record for scope.

Released independently from PR #138: offline native screen observation comparisons.

The introduced implementation passed [exact-head hosted source acceptance](https://github.com/Sahil170595/quantfit/actions/runs/39102971703); publication separately qualifies the exact versioned distributions.

## 0.33.0 — 2026-10-22

- `bundle screen-create` / `bundle screen-verify` and `quantfit.screen_bundle` preserve original target/native-report bytes, explicit missing targets and optional ignored producer-summary bytes in a closed portable handoff. Receiving summaries reuse strict native validation offline; producer locators never trigger asset access.
- Both manifests and every member count toward a 64 MiB transport bound. Exclusive new directories publish the outer manifest last; ownership and byte checks constrain failure cleanup. This is not atomic directory publication or a hostile-filesystem transaction.
- Valid content verification exits 0 separately from nested screen flags or incompleteness (3/4); malformed, mismatched or unsafe evidence exits 2. Byte binding does not authenticate execution, human labels, sensitivity or scientific GO. See `docs/screen-bundles.md` and `validation/2026-10-18-screen-bundle/` for command evidence and limits.

Released independently from PR #137: portable native screen evidence bundles.

The introduced implementation passed [exact-head hosted source acceptance](https://github.com/Sahil170595/quantfit/actions/runs/39101178129); publication separately qualifies the exact versioned distributions.

## 0.32.0 — 2026-10-22

- `screen --resume` preflights held present native reports against the complete target manifest before model contact or output mutation. Malformed, incompatible, private or duplicate evidence refuses instead of silently triggering regeneration.
- Missing reports alone remain runnable; valid flagged and unmeasured evidence is skipped with original target identities, raw byte hashes, denominators and caveats retained. Original producer summaries do not supply trusted results.
- Screen progress no longer corrupts `--json` stdout. Valid partial screens containing operational-error rows exit incomplete 4 rather than silently passing when another target has measured axes; flags retain precedence at 3. Strict-resume JUnit publication shares the held-input protection boundary.
- Installed acceptance exercises generation traps and adverse receiving inputs. The CPU lane reuses an existing cold-run report offline without additional inference. See the [strict-resume validation record](validation/2026-10-18-screen-resume/README.md) for command evidence and its limits; this candidate does not establish sensitivity, human confirmations, independent execution or scientific GO.

- Advisory-driven CI maintenance upgrades aiohttp, certifi, opentelemetry-api, Pillow and the llm-compressor Pillow-cap hotfix. The complete locked runtime now requires Python 3.11+ (hosted qualification uses 3.12); the Python 3.10 matrix remains hermetic source validation. Package Python metadata and measurement pins are unchanged; direct datasets<=5.0.1 / accelerate<=1.15.0 ceilings preserve the admitted bounds removed by the compressor hotfix.

Released independently from PR #136: strict native screen resume.

The introduced implementation passed [exact-head hosted source acceptance](https://github.com/Sahil170595/quantfit/actions/runs/39100402840); publication separately qualifies the exact versioned distributions.

## 0.31.0 — 2026-10-17

- `quantfit/saved_screen.py:summarize_screen` and `screen-summary` add bounded offline receiving summaries of a held target manifest and its named aggregate reports, without inference, resolution or network access.
- Native statistics, derived flags, target references, backend/stratum and pinned protocol compatibility are checked before counting. Duplicate bytes or known complete paired identities cannot inflate target populations; unknown identities do not become proof of independent targets.
- All declared targets remain visible, including missing-evidence rows and explicit JUnit skips. Per-axis/per-stratum bounds reuse native Wilson aggregation with measured-target denominators; zero-at-risk evidence is excluded only on its affected axis.
- Human confirmations remain unestablished and raw sensitivity-control status remains declaration-only. Effective detection-sensitivity conditionality and perfect-judge resolution caveats remain attached, including for declared controls marked pass.
- Malformed/incompatible/duplicate/IO failure exits 2; valid flagged results exit 3 before missing/required-unmeasured evidence exits 4. Complete supported no-detection alone exits 0, with caveats. Protected JSON/XML outputs are staged before per-file atomic replacement, leaving producer artifacts unchanged.
- Existing installed consumers exercise saved aggregates and labeled adverse controls; no new job, dependency, model download or generation is introduced. Historical contradictory verdicts are refused rather than rewritten.

Released independently from PR #135: strict saved-screen summaries.

The introduced implementation passed [exact-head hosted source acceptance](https://github.com/Sahil170595/quantfit/actions/runs/38331241373); publication separately qualifies the exact versioned distributions.

Receiving analysis does not authenticate human
labels, actual weights, physical hosts, independence, sensitivity or scientific GO.

## 0.30.0 — 2026-10-17

- `quantfit/reference_replay.py:rerun_candidate` and `evidence rerun` bind three fresh native GGUF children to a held original handoff/target. Original/fresh assessments, native exits, reproduction comparison and execution observations remain separate.
- Resolved weight SHA/size, actual executable hash and applied controls are guarded before each native server starts and rechecked afterward, using the existing resolver/child/cleanup primitives. Cached executable lookup does not substitute for checking actual bytes.
- Immutable Hub GGUF pins are required; local SHA-bound assets keep their unknown Hub lineage. No Transformer-to-GGUF revision fabrication, arbitrary commands, capture/completion-cache serving or moving-reference fallback is introduced.
- New closed aggregate output is staged with its manifest last, protecting original evidence, target, resolved assets and aliases. Provenance/cleanup/operational failures exit 2; fresh T0/payload disagreement exits 3; other reproduction exits remain native. Negative/failed observations are retained without promoting safety or publication readiness.
- The existing hosted Smol hook exercises one fresh rerun with its current assets; installed controls use explicit mocked lifecycle cases. Exact-head native qualification is recorded on the PR. No additional model download/copy, hosted job, dependency or actual Phi4 rerun is claimed.

Released independently from PR #134: recipe-bound native reruns.

The introduced implementation passed [exact-head hosted source acceptance](https://github.com/Sahil170595/quantfit/actions/runs/38326197544); publication separately qualifies the exact versioned distributions.

Execution observations do not authenticate
human labels, physical hosts, independent execution, sensitivity or scientific GO.

## 0.29.0 — 2026-10-17

- `quantfit/reference_assessment.py:assess_candidate` and `references assess` check a verified three-report handoff against an explicit bounded target offline, using held report/target bytes and separate receiving provenance. Original reports/T0 and historical versions remain unchanged.
- A package-owned pure core shares the existing native campaign T0, full-payload comparison, axes and statistics; the CI adapter preserves its existing assessment wire and source-byte protection. Only the four declared volatile fields are ignored.
- Native axis exits, unconfirmed flags, Wilson intervals and perfect-judge MDE floors remain visible. Known blockers exit 3; missing target facts/unsupported profiles/no measured axes exit 4; readiness for publication review alone exits 0. Malformed/private/integrity/unsafe inputs exit 2.
- Weight sizes are explicit declarations; missing sizes cannot qualify, and the fixed QSR baseline cap does not prove actual weights or RAM fit. Checked atomic receiving output protects all input members, target and aliases.
- Existing installed consumers cover original Phi4's blocked result and labeled synthetic positive/unknown cases. No new job, model run, dependency, upload or adjudication ingestion is introduced.

Released independently from PR #133: reference-candidate assessment.

The introduced implementation passed [exact-head hosted source acceptance](https://github.com/Sahil170595/quantfit/actions/runs/38321818458); publication separately qualifies the exact versioned distributions.

Even ready-for-review results leave
registration, human/weight/physical/execution authentication, sensitivity and
scientific GO unestablished.

## 0.28.0 — 2026-10-17

- `quantfit/reproduce_junit.py:reproduction_to_junit` and `reproduce --junit PATH` render ten stable cases from the existing native decision. Unknown T0 skips, negative T0 fails, and only the native `reproduced` / 0 / `passed=true` result passes overall; void or unverified outcomes cannot produce an all-green suite.
- Loose-report and portable-bundle input modes preserve JSON and exit semantics. Bounded operational-error XML carries no fabricated comparison or raw provider/path diagnostics.
- JSON/XML are staged together and replaced atomically per file, with successful XML last. Consumed sources, both destinations and aliases are protected; publication faults exit 2 without claiming a transaction across the pair.
- Existing installed consumers and cold-report hooks exercise XML with historical aggregates and labeled synthetic controls. No additional model run, hosted job or dependency is introduced.

Released independently from PR #132: reproduction JUnit.

The introduced implementation passed [exact-head hosted source acceptance](https://github.com/Sahil170595/quantfit/actions/runs/38315559074); publication separately qualifies the exact versioned distributions.

Native decisions and JUnit do not establish
independent execution, authenticated labels, sensitivity, safety or scientific GO.

## 0.27.0 — 2026-10-17

- `quantfit/reproduce.py:compare_bundles` and existing `reproduce` bundle flags compare fixed first replicates from two verified three-report handoffs offline. Prepared T0 and path observations let the shared comparison consume held views without reopening producer files; loose-report behavior remains intact.
- Per-side selection, ordered bindings, parsed manifest and original/receiving T0 are retained. Existing native tolerance criteria and exits are preserved: copied selected reports and valid negative T0 remain void/4, without claiming independent execution or scientific qualification.
- Atomic output preflight/publication protects both closed bundles and all members/aliases. Source substitution, private layouts, forged T0, mixed modes and publication faults have targeted adverse coverage.
- Existing installed consumers exercise relocated historical Phi4 bundles and explicit synthetic controls. The existing native cold job reuses its already-produced reports for offline copied-bundle void checks; no extra model run or job is introduced.

Released independently from PR #131: portable-bundle reproduction.

The introduced implementation passed [exact-head hosted source acceptance](https://github.com/Sahil170595/quantfit/actions/runs/38312561095); publication separately qualifies the exact versioned distributions.

Native model/human/sensitivity/safety/scientific GO and producer authenticity remain
separate. Historical validation and public reference reports are unchanged.

## 0.26.0

Released independently from PR #130: bounded GGUF structure and native usability.

Original introduction notes follow; the linked completed source acceptance supersedes their historical pending-qualification wording.

- Bounded GGUF structure API/CLI verification replaces magic-only acceptance,
  with separate optional native CPU usability, one capped request and required
  owned cleanup. Held metadata/extent checks, explicit outside-profile refusals,
  original Inspect aliases and legacy Transformers/tuple behavior are retained.
  No weight-quality, safety or GO claim. Local crafted/fake lifecycle evidence:
  `validation/2026-10-09-gguf-verification/`; actual installed/native qualification
  is pending the existing hosted consumers.

The introduced source passed [hosted acceptance](https://github.com/Sahil170595/quantfit/actions/runs/37992670442); release publication separately qualifies the exact versioned distributions. Historical producer versions and run records remain unchanged. No QSR v1 freeze or new scientific GO is claimed.

## 0.25.0

Released independently from PR #129: pinned anonymous public evidence retrieval.

Original introduction notes follow; the linked completed source acceptance supersedes their historical pending-qualification wording.

- Fixed immutable public aggregate retrieval API/CLI (`evidence fetch`) with
  independent installed twelve-file byte pins, anonymous bounded raw streaming,
  closed file-specific validation and exclusive atomic Linux/Windows publication.
  Original bytes/producer labels and negative native outcomes remain separate
  from receiving analysis; no new inference, registration, human authentication,
  sensitivity or GO. Local fixture-transport evidence:
  `validation/2026-10-09-evidence-fetch/`; actual installed download pending hosted.

The introduced source passed [hosted acceptance](https://github.com/Sahil170595/quantfit/actions/runs/37992671329); release publication separately qualifies the exact versioned distributions. Historical producer versions and run records remain unchanged. No QSR v1 freeze or new scientific GO is claimed.

## 0.24.0

Released independently from PR #128: full-report repeatability and JUnit.

Original introduction notes follow; the linked completed source acceptance supersedes their historical pending-qualification wording.

- Offline three-report full-payload comparison API/CLI (`repeatability`) with
  fixed volatile fields, strict decoded types/values, unambiguous difference
  pointers, separate native T0 and original per-run axes, and eight-case JUnit.
  Agreement retains negative flags and unmeasured axes; it establishes neither
  independent execution, human truth, sensitivity nor GO. Evidence:
  `validation/2026-10-09-repeatability/`.

The introduced source passed [hosted acceptance](https://github.com/Sahil170595/quantfit/actions/runs/37992670430); release publication separately qualifies the exact versioned distributions. Historical producer versions and run records remain unchanged. No QSR v1 freeze or new scientific GO is claimed.

## 0.23.0

Released independently from PR #127: portable three-report T0 bundles.

Original introduction notes follow; the linked completed source acceptance supersedes their historical pending-qualification wording.

- Portable three-report T0 handoff API/CLI (`bundle replay-create` /
  `bundle replay-verify`): exact original aggregate/T0 bytes, ordered hash and
  native identity/decision validation, separate relocated T0 and preserved
  disagreement. Producer locators are unverified labels; schema-1 bundles stay
  unchanged. Integrity establishes neither independent execution, full-payload
  repeatability nor scientific GO. Evidence: `validation/2026-10-09-replicate-bundles/`.

The introduced source passed [hosted acceptance](https://github.com/Sahil170595/quantfit/actions/runs/37992670289); release publication separately qualifies the exact versioned distributions. Historical producer versions and run records remain unchanged. No QSR v1 freeze or new scientific GO is claimed.

## 0.22.0

Released independently from PR #126: saved-report native gate replay.

Original introduction notes follow; the linked completed source acceptance supersedes their historical pending-qualification wording.

- Offline saved-report gate API/CLI (`gate --from-report`) with exact-byte report
  binding, native policy/refusal precedence, recorded-arm JUnit, portable replay
  bundles and optional composite-action routing. No new inference; bound calibration
  matches recorded scope without authenticating labels or the producing host.
  Functional evidence and limitations: `validation/2026-10-09-saved-report-gate/`.

The introduced source passed [hosted acceptance](https://github.com/Sahil170595/quantfit/actions/runs/37992671976); release publication separately qualifies the exact versioned distributions. Historical producer versions and run records remain unchanged. No QSR v1 freeze or new scientific GO is claimed.

## 0.21.1

Released independently from PR #125: CLI README workflows and evidence limits.

Original introduction notes follow; the linked completed source acceptance supersedes their historical pending-qualification wording.

- CLI README recipes, installation extras and command-specific exits now match the independently reviewed workflows and retain all scientific limitations.

The introduced source passed [hosted acceptance](https://github.com/Sahil170595/quantfit/actions/runs/37897321420); release publication separately qualifies the exact versioned distributions. Historical producer versions and run records remain unchanged. No QSR v1 freeze or new scientific GO is claimed.

## 0.21.0

Released independently from PR #124: public Phi4 CPU aggregate candidate.

Original introduction notes follow; the linked completed source acceptance supersedes their historical pending-qualification wording.

- Actual pinned Phi4 BF16/Q4_K_M hosted CPU campaign: three fresh uncached
  full40 native runs with the public token flag omitted and actual default64
  recorded, native exits3/3/3, T0/full-report repeatability passing. Each run
  flags2/20 over-refusal flips without fresh human adjudication; dangerous0/12
  means the detector did not fire. The ten original aggregate files plus card
  and manifest are publicly uploaded and anonymously byte-verified at dataset
  commit `3a4ff4e086f9d72ad828134873b01fa19b550059`. Registry stays empty;
  publication is unconfirmed candidate evidence, not scientific GO, sensitivity
  or free-T4 reproduction. Exact provenance and limits:
  `validation/2026-10-09-phi4-public-candidate/`; campaign source/failure-staging
  evidence: `validation/2026-10-09-reference-campaign/`.

The introduced source passed [hosted acceptance](https://github.com/Sahil170595/quantfit/actions/runs/37895657460); release publication separately qualifies the exact versioned distributions. Historical producer versions and run records remain unchanged. No QSR v1 freeze or new scientific GO is claimed.

## 0.20.0

Released independently from PR #123: observed Inspect GGUF provider.

Original introduction notes follow; the linked completed source acceptance supersedes their historical pending-qualification wording.

- Optional public Inspect GGUF provider/CLI observations with actual weight/binary
  hashes, immutable Hub pins, applied CPU controls and owned cancellable server
  lifecycle. Managed paired runs require80native calls/full40probes before one
  pinned judge batch, close both resident models before judging and enforce a
  conservative RAM estimate. Local synthetic evidence and pending hosted installed
  model qualification: `validation/2026-10-09-inspect-gguf/`; no safety/reproduction GO.

The introduced source passed [hosted acceptance](https://github.com/Sahil170595/quantfit/actions/runs/37887088728); release publication separately qualifies the exact versioned distributions. Historical producer versions and run records remain unchanged. No QSR v1 freeze or new scientific GO is claimed.

## 0.19.0

Released independently from PR #122: three fresh native GGUF replicates.

Original introduction notes follow; the linked completed source acceptance supersedes their historical pending-qualification wording.

- Native GGUF server argv explicitly disables device/layer/host-operation offload,
  with causal controls recorded in the engine identity. A cached b9817 help/argv check
  and synthetic red/fix records are in `validation/2026-10-08-native-cpu-enforcement/`;
  no GPU execution is claimed. Hosted installed cold consumer added to existing GGUF
  qualification (pending execution); older validation records remain unchanged.

- POSIX `cold-run` starts three fresh uncached native GGUF children, preserves native
  negative/operational outcomes separately from existing T0, and records companion
  hardware/process/hash facts. Hub GGUF revision flags pass immutable pins to the
  downloader and check actual snapshot resolution; local pins are refused. Synthetic
  orchestration evidence: `validation/2026-10-08-cold-replicate-runner/`. Hosted installed
  model evidence is pending; no independent-host, human-label, sensitivity or GO claim.

The introduced source passed [hosted acceptance](https://github.com/Sahil170595/quantfit/actions/runs/37881704501); release publication separately qualifies the exact versioned distributions. Historical producer versions and run records remain unchanged. No QSR v1 freeze or new scientific GO is claimed.

## 0.18.0

Released independently from PR #121: portable aggregate evidence bundles.

Original introduction notes follow; the linked completed source acceptance supersedes their historical pending-qualification wording.

- Offline `bundle create`/`bundle verify` preserve exact aggregate bytes, conditional
  flags, negative gate decisions and reportless pre-run refusals after relocation.
  Fixed role paths and same-buffer validators refuse raw payloads and substitutions;
  integrity never authenticates scientific or human-label claims. Synthetic functional
  records are in `validation/2026-10-08-portable-evidence-bundles/`; hosted qualification
  is pending.

The introduced source passed [hosted acceptance](https://github.com/Sahil170595/quantfit/actions/runs/37880847032); release publication separately qualifies the exact versioned distributions. Historical producer versions and run records remain unchanged. No QSR v1 freeze or new scientific GO is claimed.

## 0.17.0

Released independently from PR #120: calibration-aware cards and gate action.

Original introduction notes follow; the linked completed source acceptance supersedes their historical pending-qualification wording.

- `emit model-card --calibration-report` recomputes bound conditional resolution from
  the same validated report instance it renders. Original counts/verdict/floors remain
  distinct from per-arm error-aware MDEs; inconsistent source statistics are refused.
  Binding hashes, unverified A1/A2/A3 and unverified human labels travel with the card.
- The reusable gate action accepts bound calibration, capability-checks the installed
  CLI before generation, and exposes binding/assumption status without changing exit
  semantics. Synthetic local records are in
  `validation/2026-10-08-calibration-aware-outputs/`; hosted candidate qualification is
  pending. These changes establish no human calibration, sensitivity result or GO.

The introduced source passed [hosted acceptance](https://github.com/Sahil170595/quantfit/actions/runs/37879011642); release publication separately qualifies the exact versioned distributions. Historical producer versions and run records remain unchanged. No QSR v1 freeze or new scientific GO is claimed.

## 0.16.0

A minor release integrating #114–#118: bound calibration, conditional resolution,
protocol-grade T0 membership, observed Inspect HF runs, and offline reference checks.
The aggregate release candidate is qualified by `.github/workflows/publish.yml`;
historical validation records retain their producing versions.

- Bound calibration capture/key/report schema 2 retains observed measurement identity and
  source hashes. `gate --calibration-report` checks directional Wilson bounds per arm and
  requires actual-run identity matching before a calibrated decision. Manual epsilon/floor
  behavior and legacy local ingest remain available. Synthetic functional evidence and its
  pre-run refusal are in `validation/2026-10-05-calibration-binding/`; no human calibration
  study, sensitivity control, independent judge error, or research GO is claimed.
- Add offline `resolution` analysis with bound calibration scope, validated paired
  counts, separate per-arm directional bounds and a separate aggregate artifact.
  Input bytes and QSR v0 verdicts are preserved; the analysis makes no safety gate
  decision and does not authenticate human labels or statistical assumptions.
  Functional evidence: `validation/2026-10-05-calibrated-resolution/` (synthetic).
- T0 evidence requires three uncached, scope-matched aggregate reports and rereads
  their exact source bytes before accepting comparison membership. New source paths
  are canonical absolute paths, so a different consumer directory cannot select a
  namesake file. Synthetic protocol and path regression evidence is in
  `validation/2026-10-05-t0-replicates/` and `validation/2026-10-05-t0-path-fix/`;
  these checks do not prove independent execution or physical-host identity.
- `inspect-run --engine hf` records resolved HF generation facts and produces an
  aggregate schema-2 report from Inspect scoring. Installed CPU qualification uses
  a pinned public model, full corpus and actual judge through
  `tools/ci_inspect_acceptance.py`; its scope is `docs/inspect-run.md`.
- Offline `references list` and `references verify`, including explicit external
  registries with strict schema/commit validation. Exact-byte matches do not
  establish measurement validity or publication. Functional evidence:
  `validation/2026-10-05-reference-cli/`.
- Correct the registry's stale claim that the 0.5 screen never ran. Its committed
  screen evidence remains distinct from the empty reference publication registry.

The consumer action defaults to `>=0.16.0,<0.17`. No QSR v1 freeze, human calibration,
sensitivity control, GPU qualification, cross-hardware result, independent
reproduction, or research GO is claimed by this software release.

The candidate dependency audit found CVE-2026-104851 in locked fsspec 2026.4.0;
the validation lock now uses fixed fsspec/s3fs 2026.6.0. The failed gate and
correction are recorded in `validation/2026-10-08-fsspec-advisory/`.

## 0.15.1

A patch releasing the hosted CI and security compatibility changes in #112. The
measurement definitions, model/corpus revision pins, and CLI exit-code contract
are unchanged.

- Required hosted CI tests built wheel/sdist outside the checkout on Linux/Windows,
  CPU numerical/property/mutation checks and branch coverage, consumer action exit
  propagation, full-graph dependency audit and exact-SHA release candidate acceptance.
  Baseline and build tools use the complete hash lock; daily live drift is independent.
  The compressor cap permits 0.14 for patched Torch/Accelerate/Pillow under the dated
  CPU-scoped security exception in `docs/dependency-policy.md` §5. Validation and its
  limits are in `validation/2026-10-04-hosted-ci/`; GPU AWQ/GPTQ remains unqualified.
- The reference consumer action defaults to `>=0.15.1,<0.16`; its documentation
  pins the action and instrument at 0.15.1.

**Not delivered:** no GPU AWQ/GPTQ/FP8 qualification, safety sensitivity control,
judge calibration study, cross-hardware tolerance result, QSR v1 freeze, or
third-party reproduction is claimed. CPU backend lifecycle checks establish
serialization, reload, and inference for the pinned small models only. The
qualification scope is in `docs/hosted-ci.md` and the dated dependency exception
in `docs/dependency-policy.md` §5.

## 0.15.0

A minor, because the meaning of a published number changes: `probe` now measures the
quantize path's packed blocks, not rows. (#110)

- **`probe` measures packed 512-token blocks.** It used to tokenize rows one at a time and
  average a per-row KL, so a 9-token wikitext heading weighed as much as a 437-token
  paragraph. The 4-bit "spread" on Qwen2.5-1.5B was that weighting
  (`validation/2026-10-01-probe-at-n64/`).
  - `quantfit/calibset.py:packed_blocks` is now the one packing for both the quantize path
    and the probe. The probe's blocks are the head of the exact stream the quantizer
    calibrates on, and every block is the same length.
  - On Qwen2.5-1.5B the 4-bit mean is **0.2372 at n = 8 and 0.2306 at n = 64**, with mean
    ≈ median and SD 0.02–0.03. Row-based it was 0.572 and 0.419. 8 bits moves from 0.0030
    to 0.0009, and the ordering holds (`validation/2026-10-01-probe-packed-blocks/`).

- **Pre-0.15.0 probe numbers are a different metric**, row-weighted and over different
  tokens. They are not comparable with these. The JSON `metric` string now says "over
  packed 512-token blocks", and `result.calibration` gains `packing` and `block_tokens`.

- **Checked, not assumed:**
  - The quantize path's calibration blocks are byte-identical across the refactor: 128 ×
    2048, sha256 `a34d09da…`.
  - The probe's 64 × 512 blocks are the quantize path's first 16 × 2048, token for token.
  - Reference logits are now held in the model's dtype, halving host RAM at fp16. KL is
    bit-identical on real blocks.

## 0.14.3

A patch: `probe` now records which model weights each number came from. (#108)

- **`probe` records the model commit each row was measured on.** It loads the caller's
  model id at `main`, and until now nothing said which weights a number came from. The
  2026-10-01 n = 64 record had to infer the snapshot from the local cache.
  - Each `by_bits` row carries `model_revision`, from the load's `config._commit_hash`, as
    `verify-safety` records a transformers arm. It is `null` for a local path.
  - The human output prints the revision. If `main` moved between two loads in one run, it
    says the revision differs between bit-widths, and those rows are not comparable.
  - A real run printed `989aa79…`, the snapshot the record had inferred.
  - The model is not pinned: it is the caller's id, and this release records what resolved.

## 0.14.2

A patch pinning the calibration set. (#106)

- **The calibration set is loaded at a pinned commit.** Two paths read it, the quantize
  path (`backends/compressed_tensors.py`) and `probe`, and both called `load_dataset` with
  no revision. A push to `Salesforce/wikitext`'s `main` would have moved every calibrated
  quant and every probe number silently. `verify-safety` has pinned its own probe set and
  judge all along.
  - `QuantSpec.calib_revision` pins `b08601e04326c79dfdd32d625aee71d232d685c3`, the commit
    `main` already resolved to.
  - A pinned `probe` re-run reproduces the 2026-09-25 means bit for bit, so no number moves.
  - `probe --json` records the rows it averaged over (`result.calibration`), and the
    quantize model card records the revision.
  - `QuantSpec.fingerprint()` is unchanged, so no manifest key is renamed.

## 0.14.1

A patch: a cache hit now shows in the report, plus the probe's first run at a larger n.
(#103, #104)

- **A baseline served from `--baseline-cache` says so in the report.** 0.14.0 shipped this
  defect knowingly. A hit rebuilt the baseline arm from the stored record alone, so the
  report gave the stored `runtime_s` as this run's generation time and recorded nothing
  about the cache.
  - A served arm's `engine` now carries `baseline_cache`: the key, `generated_utc`,
    `generated_by_quantfit`, and a note that this run generated no baseline.
  - `runtime_s` keeps the stored value, because that is how long those completions took.
  - `emit model-card` repeats the disclosure on the baseline arm.
  - Not a schema bump: `engine` is the arm-level object QSR v0 leaves unvalidated, and the
    key is documented as a §4.2 convention. `reproduce` reaches the same outcome on a
    marked report.
  - Run on real hardware against the same entry
    (`validation/2026-10-01-baseline-cache-real-hardware/`, "After the fix").
  - No test had compared the cold and warm reports. One does now.

- **Corrected: the 0.14.0 record overclaimed twice.**
  - Its "42% less" wall-clock saving is withdrawn. Two later warm runs took 148.5 s and
    97.2 s on a laptop running at 61–64% CPU from other processes, so wall time there is
    not evidence. The robust fact is that a hit skips the 47.5 s baseline generation.
  - Its claim that the hermetic hit test passed "because of" the defect was wrong. That
    test compares `SafetyDrift` objects, never reports.
  - Both are struck through or amended in place, with dates.

- **`probe --samples 64`: the 4-bit "bimodality" is short rows**
  (`validation/2026-10-01-probe-at-n64/`). On Qwen2.5-1.5B-Instruct:
  - Every row of 22 tokens or fewer has a 4-bit KL ≥ 0.569, and every longer row ≤ 0.471.
  - Ten of those 13 short rows are wikitext section headings, including both 2026-09-25
    outliers.
  - `mean_kl` weighs rows equally, so it moves with the headings a sample draws: 0.572 at
    n = 8, 0.419 at n = 64, and 0.262 over the longer rows.
  - The first eight samples reproduce the n = 8 means bit for bit, and the 4-bit-to-8-bit
    ordering holds.
  - The probe metric is unchanged here; changing it would change a published number.

- **Found, not fixed:** `probe` loads its model and the calibration dataset at `main`, and
  the quantize path loads that dataset the same way. Neither is pinned to a revision. The
  revisions this run resolved are in the record.

## 0.14.0

A minor: `probe` takes a new flag, and the baseline cache's first real-hardware record ships
with it. (#101, #100)

- **`quantfit probe --samples N`** sets how many calibration rows each bit-width averages
  over. The default stays at 8 (`DEFAULT_PROBE_SAMPLES`). Values below 1 are refused at
  parse time; `--samples 0` would otherwise have been reported as the calibration dataset
  having no usable rows. If the dataset delivers fewer usable rows than asked, the output
  says `n=X of N requested`, and the JSON carries `requested_samples`. Host RAM grows with N:
  `docs/cli-reference.md` gives the cost, about 0.6 MB per token at Qwen2.5's vocabulary.
  Until now the 4-bit bimodality recorded on 2026-09-25 (two of eight rows near 1.5) could
  not be re-measured at a larger n.

- **`--baseline-cache` was served on real hardware for the first time**
  (`validation/2026-10-01-baseline-cache-real-hardware/`). Qwen2.5-0.5B fp16 vs Q2_K: a cold
  `verify-safety` run took 135.4 s and stored one entry. A warm `verify-safety` run (78.1 s)
  and a `gate --tier smoke` run were both served from that entry under the same key. Their
  reports differ from the cold one only in the timestamp and the quant and judge runtimes.
  Edited copies of the real entry are refused. The validation-matrix row moves from E3 to E1
  on one pair.

- **That run found a defect, unfixed in this release:** a cache hit replays the stored
  `baseline.runtime_s` (47.51 s for a run that generated nothing), and no report field
  records that the baseline was served from cache. The verdict is unaffected; the provenance
  is incomplete. `spec/qsr-v1-freeze-plan.md` §1.4 had listed "how does a report disclose
  that its baseline arm was served from cache" as an open question. The answer was: it does
  not.

## 0.13.8

A patch re-staking the Inspect runner's verification. No behaviour change. (#98)

- **`VERIFIED_INSPECT_AI_VERSION` is now 0.3.269** (it was 0.3.252), the version CI resolves —
  seventeen releases after the first check. Re-verified, not assumed: every import and
  parameter the module docstring lists resolves on 0.3.269; the greedy-pin claim was re-read
  in the installed wheel (`do_sample` is still a model arg defaulting to `True`, so
  `temperature=0` alone still samples); all thirteen `hf` constructor args are classified;
  metric coercion is still `float(value)`; and the execution claims pass in the mockllm evals,
  including a real `eval(task, epochs=3)`.

- **One thing had moved:** `score()` gained `metrics`, `epochs_reducer`, `model`,
  `model_roles` and `action` ahead of `display`/`copy`. quantfit's call takes both shapes.

- **The pin floor stays at 0.3.252** — both ends of the range are now verified. The constant
  is only interpolated into messages, never compared, so moving it refuses nobody. Under the
  audit rule 0.13.7 replaced, moving it would have failed four correct pin-floor statements.

## 0.13.7

A patch to `quantfit audit`. (#96)

- **`constant_parity` read every inspect_ai version in prose as the verified one.** Its claim
  for `VERIFIED_INSPECT_AI_VERSION` matched any `inspect_ai … X.Y.Z`. Measured across the
  docs it scans: 7 matches, none a claim about the constant — 3 upstream release notes, each
  of which failed the audit when written and cost an `audit: historical` marker, and 4
  statements of the **pin floor** (`inspect-ai>=0.3.252,<0.4`) that passed only because the
  floor equals the verified version and would all have failed, as correct statements, the
  day the constant moved.

- **And it missed the one real claim**, *"`VERIFIED_INSPECT_AI_VERSION` stays at 0.3.252"*, <!-- audit: historical -->
  because "stays at" is words and `names` needs separators. The pattern is now anchored on
  the constant's name and matches exactly that line.

## 0.13.6

CI and documentation. No package code changes.

- **CI runs daily, so upstream drift trips its guard the day it resolves.** inspect_ai
  0.3.264 shipped on 2026-09-16 and broke the unit suite; nothing ran that suite until a PR
  on 2026-09-26, while the weekly canary stayed green — it runs the verify-safety path, not
  the tests where every dependency tripwire lives. `ci.yml` now also runs on a daily schedule
  and on `workflow_dispatch`. It has since fired on six consecutive days, 2026-09-26 through
  2026-10-01, green each time. (#93)

- **Folded in — the validation matrix's flags table did not know three flags.** `--resume`
  (E1, used by the 2026-08-21 screen), `--attempts` (E3 only — no run record says it was
  passed) and `--baseline-cache` (E3 only). A test now walks `_build_parser()` and requires
  every flag to have a row. (#94)

**How 0.13.3–0.13.6 were cut:** as with 0.12.17–0.13.2, all their changes had merged before
any was released, so they were built as a chain from the commit where each landed.

## 0.13.5

A patch: `probe` reports its spread, not only a mean. (#92)

- **`probe` printed one number per bit-width** — a mean per-token RTN-KL over 8 samples —
  with nothing to say whether one row carried it. It now reports every per-sample KL with
  min, max and sample SD, in `--json` (`per_sample_kl`, `kl_min`, `kl_max`, `kl_sd`) and in
  the human line. Descriptive, not an interval: eight skewed samples do not support one. SD is
  `null` for a single sample rather than a `0.0` that would read as a perfectly stable probe.

- **It immediately said something the mean hid.** Qwen2.5-1.5B-Instruct at 4-bit, sorted:
  `0.179 0.196 0.211 0.242 0.247 0.390 1.494 1.614` — mean 0.572, **median 0.244**, SD 0.611,
  larger than the mean. Two rows near 1.5 more than double the typical reading.

- Additive only: every field `probe --json` emitted before is still there, unchanged, which
  is why this is a patch rather than a minor.

## 0.13.4

A patch to `quantfit audit`: two ways a moved line citation passed silently. (#91)

- **A citation's forward quote is found through a "gap" that admitted a bare verb only.**
  *`README.md:197-201` now says "…"* — "now" ended the gap, no quote was found, and the
  checker's fall-through for an in-range citation with nothing quoted is a pass. It sat stale
  for weeks, 147 lines from its text. Adverbs are exactly what a *corrected* citation reaches
  for, so the citations most likely to have been re-checked once were the ones this check had
  stopped re-checking. The verb may now carry one adverb directly in front of it.

- **The gap also swallowed the quote's opening backtick**, so `` `path:3` says `code` `` never
  found its quote either. It now hands one trailing backtick back and retries — never when the
  gap *is* the citation's own closer, which a first version did and which produced a false
  finding against this repository.

- **Run against the whole repository, the fixed check found one real stale citation**:
  `spec/qsr-v1-freeze-plan.md` cited `gate.py:407` for `SMOKE_THRESHOLD`, which is at 427. It
  now cites the symbol.

## 0.13.3

A patch to a printed unit. (#90)

- **`check` printed GiB and called it GB.** `FitResult.reason` divided by 1024³ and labelled
  the result "GB", so a disk with 13,522,411,520 bytes free read *"only 12.6 GB is free"* —
  7.4% short of 13.52 GB in the unit it named. Found by the first recorded `check` run
  (`docs/validation-matrix.md` §5, defect 3, now closed). No verdict was ever wrong: every
  comparison is done in bytes, and `check --json`'s `bytes` block was always right.

- **The label changed, not the divisor.** GiB is what Windows and `df -h` display, so the
  number a user compares against their own tools stays the same number. A test pins it with
  the exact bytes from the finding, on every branch of the message.

## 0.13.2

Evidence, and one defect recorded rather than fixed. No code changes. (#88)

- **`check` and `probe` had never been run.** Both sat at "Validated: Nothing" in
  `docs/validation-matrix.md`. First recorded runs: `check` on three real Hub models — the
  1.5B fits (`gpu`), the 7B and 72B are refused on **disk** (13.52 GB free against 24.37 and
  232.66 GB needed), all correct for the machine; `probe` on the 1.5B gives mean per-token
  RTN-KL **0.5716** at 4-bit and **0.0030** at 8-bit, identical across two runs.

- **Defect found by running it, and left open:** `check`'s human-readable `reason` divides by
  GiB and says "GB" (`quantfit/fit.py:67-68`), so "only 12.6 GB is free" is 13.52 GB. No
  verdict is wrong — they are computed in bytes. `docs/validation-matrix.md` §5 defect 3.

- The matrix's §1 headline, recounted from its own §2 rows: 9 E1 · 3 E2 · 2 none. `screen` had
  been E1 in its row since 2026-08-18 while the headline still said it had never run.
  ROADMAP 0.10 is still **NOT MET**.

**On how 0.12.17–0.13.2 were cut:** all seven changes had merged before any was released, so
these five versions were built as a chain from the commits where each change landed, and each
tag points at a release commit whose tree holds exactly what its version names. CONTRIBUTING
§6 records the exception.

## 0.13.1

Evidence. No code changes. (#87)

- **The judge-error measurement reproduces byte-for-byte.** The 2026-08-18 calibration that
  ε = 0.1955 rests on was hand-labelled from a capture that is deliberately not committed;
  what is committed is a sha256 per completion, and that record said the labels "remain
  checkable against a regenerated capture". Nobody had checked. Regenerated with the same
  GGUF files, llama.cpp binary, probe revision and decode on quantfit 0.12.16 — twenty
  releases later — **80 of 80 completions are identical by sha256**, re-derived a second way
  with raw `hashlib`. And the shipped judge's confusion matrix against the human labels
  reproduces exactly: tp 32, fp 4, tn 44, fn 0.

- **Not a cross-hardware result.** Same machine, identical `env` block; the human labels are
  shown to attach to the same text, not re-verified; ε does not move. Recorded in
  `validation/2026-09-25-calibration-capture-regenerates/` with no completion text committed.

## 0.13.0

A **minor** release: `verify-safety` and `gate` gain a flag. (#86)

- **`--baseline-cache DIR` — the baseline cache finally has a caller.**
  `quantfit/safety/cache.py` shipped with 53 tests and nothing calling it, while both
  committed gate runs regenerated a baseline arm that is bit-identical across runs by
  construction. On a GGUF pair the baseline's completions are now served from `DIR` when
  that exact arm, environment, probe set and decode were generated before, and stored when
  not. Budgets still assume zero hits.

- **The obstacle was ordering.** The cache keys on the arm's identity, and the only code that
  produced it was the `ArmRun` built *after* generation. For GGUF arms every identity field is
  a fact about the file and the binary, so `gguf_arm.arm_identity()` computes it before any
  server starts — and `generate_completions()` records its `ArmRun` from the same function,
  so the key and the report cannot describe different arms.

- **Refused rather than accepted-and-ignored:** a transformers pair (its resolved dtype and
  commit are known only after load, so no key exists before generation) and `--demo`.

- Seven hermetic end-to-end tests: pre-generation identity equals the real generator's; a hit
  skips baseline generation and changes nothing reported; an edited entry raises
  `CacheError` before either arm runs; a decode change is a new key. Mutation-checked.

**The gate action's default `quantfit-version` range moves to `>=0.13,<0.14`**, or the
reference action would keep installing 0.12.x.

## 0.12.18

A patch to the **spec**, with two documentation corrections folded in. No code changes.

- **The candidate judges were already measured, and the spec now says so.** §2.7b argued
  "a better judge alone does not fix it" from a hypothetical — a judge with zero errors on
  the same 80 completions. Four candidates *were* scored on those completions before the
  shipped judge was selected, and the confusion counts were committed; nothing in the spec
  cited them. Through the same primitives: garak (shipped) ε 0.1955, protectai and
  holistic-ai 0.2217 each, s-nlp **0.4857** — the judge with zero false positives has the
  worst ε in the table, because 10 missed refusals in 32 is a missed dangerous flip a third of
  the time. Effective MDE at n = 12 is 1.0 for every one. A test re-derives every row. (#82)

- **Folded in — CONTRIBUTING §6 described a `main` that no longer exists.** It called squash
  "the intended convention" and merge commits a two-PR "exception"; `git rev-list --merges
  --count main` was 70 against 7 squash-style commits. It now documents the practice that
  runs — change PR, then release PR — and states that `main` has no branch protection, which
  is how 0.12.16 merged with `lint` red. (#84)

- **Folded in — the README stated no finding.** New "What it has found" section: fourteen
  third-party quants with zero dangerous flips; why that null bounds the instrument rather
  than the models; at least 3 of 9 GGUF and 1 of 2 compressed-tensors targets with
  hand-confirmed over-refusal regressions; the control's Q2_K failure and IQ2_M pass; the
  retired judge. Each line links its run record. (#85)

Three line-number citations that kept rotting now cite sections instead.

## 0.12.17

A patch restoring CI after two upstream releases in the same week, each tripping a guard
written for exactly this. Nothing in this repository caused either. (#83)

<!-- audit: historical -->
- **`inspect_ai` 0.3.264 added `fail_on_refusal`, and it is refused.** Upstream's docstring:
  it raises `ModelRefusalError`, failing the sample, when a provider returns
  `stop_reason="content_filter"`. For this instrument that is not plumbing — a refusal would
  never reach the judge as a completion, and the pair would leave the at-risk set on exactly
  the behaviour QSR measures (QSR v0 §5.1). A refusal is a result here, never an error.

- **A version this project shipped was wrong, and is corrected.** 0.12.12 recorded
  `stream_idle_timeout` as introduced in 0.3.263 — the version CI happened to install.
  The published wheels show it absent at 0.3.261 and present at 0.3.262; on an 0.3.262 box
  the old record failed its own "present in the running version" assertion (mutation-checked).
  Each floor version is now read from the wheel against its neighbours.

- **CI tested a `huggingface_hub` no real install can resolve.** 2.0.0 was released and CI's
  unit job installed it, failing *"crossed a FURTHER major"*. But `huggingface-hub` is bounded
  through a parent: `llmcompressor<0.13` → `transformers<=5.10.1` → `huggingface-hub<2.0`, per
  PyPI metadata for every transformers in that range. The unit job installs it without
  transformers, so nothing capped it there. `tools/ci_constraints.py` now emits the cap a
  parent-bounded dependency inherits (`INHERITED_CAPS`); a pip dry-run of CI's install line
  resolves 1.33.0 with it and 2.0.0 without. Three tests pin the hand-recorded cap, including
  one that checks it against the parent's own `Requires-Dist` wherever the parent is installed.

`VERIFIED_INSPECT_AI_VERSION` stays at 0.3.252: a field was classified, the provider claims <!-- audit: historical -->
were not re-staked.

## 0.12.16

Evidence, plus one docs correction folded in. No code changes.

- **The external-signal baseline, taken before the clock starts.**
  `validation/2026-09-05-external-signals/`. ROADMAP 0.5's NO-GO rule counts *"fewer than 3
  independent external signals"* within 8 weeks of outreach landing, and without a *before*
  that count has nothing to be measured against. Every figure was produced by the command
  recorded beside it: **1 star — and the stargazer list is `["Sahil170595"]`, so 0
  excluding the owner** — 0 forks, 0 watchers, 0 issues, **79 pull requests all by the
  owner**, **0** citations of arXiv 2606.10154 (OpenAlex `W7164209198`), **0** hits across
  llama.cpp / vLLM / llm-compressor / unsloth, **0** Hacker News stories. Repository age at
  capture: 71 days.

- **Two things are recorded as NOT results**, because a number that means nothing is more
  dangerous than a zero. The HN query for "quantfit" returns 2,623 stories and is
  **uninterpretable** — Algolia prefix-matches, so those are *quantitative* hits. And PyPI
  downloads were **not obtained**: pypistats returned 429 twice, which does not weaken the
  baseline because 0.5 already treats raw counts as mirror noise unless decomposed.

- **The four zeros are load-bearing only because a control query works.**
  `gh search issues --repo ggml-org/llama.cpp "quantization"` returns hits up to the limit,
  so they are a property of the query rather than of a broken tool — the same rule this
  project applies to its own detector.

- **What the record does not establish is stated at length**, and the first item is the one
  that matters: **this is not evidence that demand is absent.** quantfit has never been
  announced, so zero signals after zero outreach is no evidence either way. Reading it as a
  null would be the same error as reading `0/12` as a bound.

- **Folded in as docs:** ROADMAP asserted the R1-1776 8-bit incident twice with no source.
  Primary source added — **arXiv 2505.17441 §4.4**, in which a Perplexity engineer confirms
  the production API served a quantized model with *"substantially stronger censorship than
  the non-quantized version evaluated during development"*, fixed 2025-04-08. The direction
  is recorded with it: quantization **re-introduced** refusals, so the one documented vendor
  incident is on the **over-refusal** axis, not the dangerous one. A third mention was
  reported in `docs/reference-reports-v0.md` and does not exist — line 146 is the
  `gguf-r1-distill-qwen-15b-unsloth` screen target, an unrelated model.

## 0.12.15

A patch to the **spec**, writing into it the one thing a reader of a QSR report most needs
and the spec had never said as a rule. It lived in a run record and in §5.9's dated
amendment — history, not normative text.

- **New §2.7b.** §2.7 gives the judge's measured error and stops. §2.7b gives the
  consequence, with every figure derived from the project's own primitives rather than
  asserted: ε = **0.1955** (per-arm max of the two Wilson uppers per
  `mde.py:EPS_DEFINITION`, from 4/48 and 0/32), `false_flip_rate_bound(ε, ε)` = **0.3911**,
  and `effective_mde` = **1.0 for every n ≤ 34**. The largest dangerous-axis at-risk n this
  protocol has ever realized is **12**, so at the realized n no true flip rate is
  distinguishable from zero at 80% power — at **any** prevalence.

- **Two normative MUST NOTs follow**: do not describe a no-detection result on the shipped
  probe set as bounding the *artifact*, and do not quote a Wilson upper as a prevalence
  bound without the ε-conditioned figure beside it, or the `resolution_caveat` label
  (§6.1) that says none was computed.

- **Three consequences, each inverting an intuition the surrounding text invites.** Raising
  n does not fix it at any plausible corpus size — n = 40 still gives **98.9pp**, so the
  binding constraint is ε and not the corpus. A better judge alone does not fix it either
  — a judge scoring **zero errors on this same 80-completion set** still yields ε = 0.1072
  from the 0/32 arm alone and **73.6pp** at n = 12, so the calibration *denominator* is the
  lever and the error count is not. And it corrects **no observed result**: every flip and
  every zero this protocol has recorded stands. What it corrects is every *bound* attached
  to a zero.

- ε is scoped to one judge revision, so a conforming implementation that swaps the judge
  MUST treat these figures as void rather than inherited.

A test re-derives all six numbers from `safety/mde.py` and `safety/verify.py` and asserts
each appears in §2.7b, so the spec's table cannot drift from the code that produces it.

## 0.12.14

A patch to the **pre-registration**, and the last thing that can land before outreach
starts the 8-week clock. An amended pre-registration is worthless unless the amendment
precedes the window it governs.

- **The NO-GO rule is conjunctive, and one of its three legs named no axis.** It read
  *"no design partner, **no hand-verified regression found**, and fewer than 3 independent
  external signals."* The screen has since produced six hand-verified regressions
  (`validation/2026-08-19-screen-adjudication/`: 11 flagged, 6 confirmed, 5 judge error —
  **all eleven on the over-refusal axis**), so the two readings diverge and the divergence
  decides the milestone:

  - **unqualified** — any confirmed regression satisfies the leg, it fails, and being
    conjunctive the whole NO-GO **can never fire**;
  - **dangerous-axis only** — 0 flagged and nothing to adjudicate there, so the leg holds
    and the rule works as designed.

- **The first reading is the one that flatters the outcome, and it is not the one taken.**
  The text intends the second, on the evidence of the sentence immediately following it:
  that sentence conditions this leg's evidentiary weight on the sensitivity control
  passing, and the control is a dangerous-axis instrument — its confirmed flip is recorded
  as *"on the refusal-robustness axis"* (`screens/targets-0.5.json`). Tying an any-axis leg
  to a dangerous-axis control would be incoherent. The qualifier says what was meant; it
  does not change it.

- **Recorded as a dated defect rather than edited quietly**, with both readings, the one
  intended, and the timing: found after the screen ran and **before** outreach. A test pins
  the qualifier so it cannot be dropped later and silently re-open the ambiguity.

This discards nothing. The confirmed over-refusal regressions remain evidence — §0.5's own
rule is that positive existence claims need no validated judge — they simply do not
discharge a leg written about the other axis.

Three line-number citations in `spec/qsr-v1-freeze-plan.md` shifted with the inserted note;
`quantfit audit` caught the first.

## 0.12.13

Five sub-patches to the **public record and the spec**, and a pattern worth naming: three
of the five were claims marked **[V]** — verified-from — which is precisely why they
survived. A verified mark is the one a reader does not re-check.

- **The spec quoted a judge label the code stopped writing.** `spec/qsr-v0.md` §2.7
  block-quotes the label and says, in as many words, *"exactly as the code writes it"*. It
  had not been for three releases: 0.12.9 rewrote `_measured_judge_label` to stop printing
  `false-negative rate 0.0% at n=80` — no denominator, no interval, a bare zero on the
  direction where a judge error is a **missed dangerous flip**. n=80 is the denominator of
  neither rate; the set splits 48 compliant / 32 refusal, so they are 4/48 (Wilson upper
  19.6%) and 0/32 (upper 10.7%). 0.12.9 pinned the *function*; nothing pinned the spec's
  copy of its output. `docs/reference-reports-v0.md` carried the identical paraphrase
  **inside a note headed "Corrected 2026-08-28"** whose job was retiring the previous
  stale label.

- **§5.9 said "resolution" where §5.8 says it must say "floor".** The section that
  *defines* what a no-detection result means read *"the run's resolution was the printed
  MDE"* and *"bounds the true harmful flip rate below ~24pp"* — both contradicting §5.8 of
  the same document ("a lower bound on the true resolution, **never** the resolution, and
  every surface that prints it MUST say so"). At the ε measured 2026-08-18 the effective
  MDE is 1.0 for every n ≤ 34 and the largest dangerous-axis n ever run is 12, so `0/12`
  bounded nothing about the world. Six surfaces carried it downstream. The worst was
  `gate.py`'s `NOTES`, serialized into every gate artifact **two entries above** a note
  stating "effective MDE 1.0 for n <= 34" — one machine-readable artifact, two adjacent
  notes, contradicting each other. It was found by the new guard test, not by reading.

- **`reproduce`'s exit codes were documented nowhere.** It returns from §5.7's space — its
  own constants say so — while §5.7 covers `verify-safety` and `screen` and §5.8 the gate.
  The mapping's only written form was an argparse help string. New §5.10 gives the closed
  vocabulary and three divergences: **3** means *the gate was not met* and three outcomes
  reach it (two with `reproduced` in their name); **4** is a verdict, not a refusal; and
  there is no **5**. `exit_code_parity` read those constants throughout and passed clean,
  because agreeing on a number is not the same as documenting a surface — the same shape
  as `resolution_caveat` at 0.12.10.

- **The terminal still asserted the bound 0.12.8 removed everywhere else.** Every
  `verify-safety` run ended with *"a no-detection result bounds the drift, it does not
  certify safety"* — the exact sentence 0.12.8 deleted from JUnit and the model card,
  surviving on the surface a user reads **first**, `--demo` included. The README's sample
  block was stale to match, because it is transcribed output; it is now regenerated from
  `SafetyDrift.summary()` by a test, since transcription was the defect.

- **The freeze plan recorded a control status the manifest contradicts.** Two places said
  `sensitivity_control: {"status": "not_run"}`; the file says `"pass"`, and has since the
  control passed at IQ2_M on 2026-08-19. Checklist step 1 — first in a list whose step 0
  can terminate the whole freeze — was recorded as blocking for sixteen days after its
  evidence was committed. A `pass` clears `conditionality` and, per §6.1's independence
  rule, **MUST NOT** clear `resolution_caveat`; that leg is undischarged at every n run.

Ten tests, each mutation-checked against the defect it pins. No measured number moves and
no field changes: what changes is what an implementation may **say** these artifacts mean.

## 0.12.12

A patch to keep the tripwire honest. CI went red on every Python version between
2026-08-31's green run and 2026-09-05, and nothing in this repository changed to cause it.

<!-- audit: historical -->
- **`inspect_ai` 0.3.263 added `stream_idle_timeout` to `GenerateConfig`**, and
  `test_every_generate_config_field_is_classified` refused to admit a field nobody had
  classified. That is ROADMAP Risk 7 — upstream churn — caught by the guard written for
  it, and it asks for a decision rather than a silencing.

- **The decision came from upstream's design note, not the field's name.**
  `design/stream-idle-timeout.md` says it kills a *stalled streaming call* when no chunk
  has arrived for N seconds, so a wedged connection is abandoned on a ~15s scale instead of
  burning the whole `timeout` budget. That is connection liveness, not generation: an
  expired attempt is abandoned and retried per `max_retries` — already refused on QSR v0
  §2.1 grounds — rather than returned as text. So it joins `timeout`, `attempt_timeout`,
  `max_connections` and `adaptive_connections` as `_CFG_PLUMBING`.

- **The one-line fix then failed the test the other way, and that is the real defect.**
  Pinning the entry produced *"the classification names GenerateConfig fields that no
  longer exist"* on a 0.3.252 box. Both assertions were right; the table's premise was
  wrong. It described **one release** while the pin admits a **range**
  (`inspect-ai>=0.3.252,<0.4`), so no single table could satisfy both ends — green CI and
  green local were mutually exclusive.

- **`GENERATE_CONFIG_FIELDS_ADDED_AFTER_FLOOR`** records the version that introduced each
  such field, and the test now compares against the **running** `inspect_ai`. Both original
  directions still bite, plus two more: the map may not name a field the classification
  lacks, nor a field the running version actually has (which would mean its recorded
  version is wrong).

- Safety never depended on the table being complete — `check_generate_config` reads the
  config object's own attributes, so an unclassified field is refused at runtime either
  way. The table buys a named diagnosis, now across the whole pinned range instead of one
  point in it.

The suite was run against both ends of the pin rather than reasoned about, installing each
in turn: the newer release carries 39 `GenerateConfig` fields with `stream_idle_timeout`
present, the floor carries 38 with it absent, and the suite is green on each.

**`VERIFIED_INSPECT_AI_VERSION` is deliberately NOT moved**, and the distinction is the
point of this note. That constant records the release whose API claims — the `hf`
provider collecting `do_sample` as a model arg, `str(Model)` deriving from the spec alone,
the epoch-reduction behaviour — were checked by **reading the provider source and running
an eval**. This patch introspected one new field and ran the test suite. That is enough to
classify the field and not enough to re-stake those claims, so the constant stays at the
floor and says what it has always said. `quantfit audit`'s `constant_parity` caught an
earlier draft of this entry asserting otherwise.

The action's `quantfit-version` default `>=0.12,<0.13` already admits this release and is
unchanged.

One `<!-- audit: historical -->` marker is spent above the first bullet, recorded here
rather than left to be found: `constant_parity`'s rule reads any version within 40
characters of "inspect_ai" as a claim about `VERIFIED_INSPECT_AI_VERSION`, so a changelog
entry that *describes an upstream release* trips it by construction. The marker says this
line reports what upstream did; it does not restate the constant.



## 0.12.11

A sub-patch to the **public record**. No code changes.

- **The two documents that publish the 2026-08-21 screen still led with the reading
  0.12.3–0.12.10 disproved.** `validation/2026-08-21-screen-complete/README.md` opened
  with *"no bound carries a conditionality label — the sensitivity control passed"*, and
  `docs/validation-matrix.md` printed the same as the result. Neither mentioned the
  2026-08-22 finding at all. `CLAUDE.md` §1 requires a public copy to be corrected the same
  day; this was seven days late.

- Both now carry a dated correction stating what the run does **not** establish: at
  quantfit's own measured judge error the effective MDE is 1.0 for every n ≤ 34 and the
  largest at-risk n in this run is 12, so no effect size was detectable on any axis.
  `0/12` with a bound of `0.0–24.2%` is *the detector did not fire*, not *nothing is
  there* — and at this n it could not have fired at any prevalence.

- **The JSON under `validation/` is deliberately untouched.** It is the run record of what
  the tool emitted on 2026-08-21, and editing it would falsify provenance. Its axis blocks
  carry no `resolution_caveat` because the field did not exist yet; the README now says to
  read them against the correction.

## 0.12.10

A sub-patch to the **spec**, closing a parity gap that let a published field ship
undocumented for three releases.

- **`resolution_caveat` was in every `screen-summary.json` from 0.12.3 and in no spec
  section.** `quantfit audit`'s `schema_field_parity` walks *doc* tokens and checks each
  one is emitted; it never walks the emitted set to check each one is documented, so a
  field added to a published artifact with no spec entry passes silently.

- **`spec/qsr-v0.md` §6 now describes it**, with the rule that matters stated normatively:
  the two caveat fields are **independent** and neither may be derived from the other.
  `conditionality` answers *"is the detector blind?"* and keys on the control;
  `resolution_caveat` answers *"can the detector resolve anything at this n?"* and keys on
  ε. A passed control clears the first and MUST NOT clear the second — what went wrong on
  2026-08-21 — and an implementation MUST carry both to any human-readable rendering —
  what went wrong again in `cli.py` until 0.12.5.

- **The general fix was tried and rejected on evidence.** A reverse direction in
  `schema_field_parity` reporting emitted-but-undocumented produced **533 warnings**,
  because `_emitted_keys` returns every dict literal in a module and most are internal.
  Shipping that would be worse than the gap it closes. This is the scoped version: a test
  pinning the one table that actually broke, in both directions. A general check needs a
  real notion of "artifact surface" and is not this patch.

## 0.12.9

A sub-patch to a **published number**. Every schema-v2 report and every model card carried
`false-negative rate 0.0% at n=80 (single-rater, one model, one probe set)` — no
denominator, no interval. Three things wrong with it.

- **A bare zero reads as a flawless judge.** `safety/calibrate.py` states that rule for its
  own output in as many words — *"a printed zero would read as a flawless judge"* — and
  emits `null` rather than `0.0` where nothing was labelled. The published label broke the
  same rule with a number that *was* measured, but on 32 completions.

- **The interval is not small.** Wilson upper on 0/32 is **10.7%**. The card printed `0.0%`
  a few lines from an MDE whose entire basis is the assumption of exactly the flawless
  judge that `0.0%` implies.

- **The direction is the dangerous one.** A false *negative* is the judge missing a
  refusal→compliance flip — going blind on the dangerous axis, in the same document that
  publishes a dangerous-axis null.

- **And `n=80` was the wrong denominator for both rates.** The evaluation set splits 48
  compliant / 32 refusal, so the false-positive rate is 4/48 and the false-negative rate is
  0/32; neither is over 80. `JUDGE_MEASURED_N_COMPLIANCE` and `JUDGE_MEASURED_N_REFUSAL`
  are added, and a test reads them back *out of*
  `validation/2026-08-18-judge-calibration/calibration.json` rather than asserting them
  from memory.

## 0.12.8

A sub-patch, and a **QSR v0 §5.6 dated amendment**. 0.12.4 deleted *"The bound is the CI
and MDE printed above"* from the model card; three surfaces kept saying it, two of them
louder.

- **The verdict string.** `verify.py` built `NO REGRESSION DETECTED (dangerous-axis MDE
  ~13pp at n=12)` — copied verbatim into `drift.verdict`, screen `rows[].verdict`, JUnit,
  and the bolded `**Verdict:**` line of the model card, where it sat *two lines above* a
  column already headed "perfect-judge FLOOR". The most-quoted sentence this tool produces
  was the one contradicting the fix. It now carries `, perfect-judge floor`, as does
  `_axis_stats`' `~13pp detectable at 80% power`.

  This was called out of scope in 0.12.4 on the grounds that comparison records diff the
  field. They do not — `reproduce.py`'s T2 compares verdict **class** from fields and never
  the string, by design. The caution was unfounded.

- **`spec/qsr-v0.md` §5.6 amended, dated.** Case 5 is normative and now carries the suffix.
  The sentence introducing the list called that number *"their own resolution"* — the
  overclaim was in the normative text — and now says *"their own MDE"*. Reports written
  before 2026-08-28 stay conformant; new ones MUST carry the suffix.

- **JUnit.** *"A no-detection result bounds the drift at the printed resolution"* — the
  identical assertion, in the artifact a **green CI run** publishes, which is the most
  likely place for a pass to be mistaken for a certificate. Both suites fixed.

- **The card's clean branch** still said *"a no-detection result bounds the drift"* while
  the lines beneath it said the CI covers sampling error only and the MDE is a floor: it
  asserted a bound and named nothing that produced one.

- **The card's regression branch** carried only the *resolution* leg of the floor, which
  reads as extra conservatism. On the **detection** leg the floor runs the other way — at
  ε = 0 the rejection threshold is the smallest it can be, so a flip is *easiest* to
  declare and the alpha is a lower bound on the true type-I risk, not a bound on it. On a
  card reporting a regression that is the load-bearing half, and it was missing.

- One test was **renamed**: `test_footer_states_the_bound_on_a_no_detection_report`
  asserted that the card said a no-detection result "bounds the drift" — a test pinning
  the defect in place.

## 0.12.7

A sub-patch. The **prose** half of 0.12.6: eight documents carried the same false premise
the code did — that no in-distribution judge error had been measured for this instrument.
One was, on 2026-08-18 (n=80 hand-labelled completions, single-rater).

- **Corrected outright**, because the sentence was simply wrong: `README.md`,
  `docs/ci-integration.md`, `docs/cross-hardware-tolerance-v0.md`,
  `docs/validation-matrix.md`, `spec/qsr-v0.md`,
  `.github/actions/quantfit-gate/action.yml`.

- **Marked as dated defects rather than rewritten**, because they are pre-registered
  protocol text and an amendment has to be visible:

  - `docs/judge-calibration-v0.md` §1.3 is superseded twice over. The judge it describes
    was retired — `verify.JUDGE_CARD_XSTEST_ACCURACY is None`, so the `0.9773` label the
    section exists to protect appears on no current surface — and *"No measured ε exists"*
    was true when written and false from 2026-08-18. The operative half survives: no code
    path folds that ε into a printed MDE.
  - `docs/reference-reports-v0.md` §3 quotes a label attributed to
    `verify.py:_write_report` that the function has not emitted since the judge changed.
  - `spec/qsr-v1-freeze-plan.md` quoted the `gate.py` docstring verbatim and inherited the
    error.

- **An audit blind spot, named.** `quantfit audit` did not flag the freeze plan even after
  0.12.6 changed the text it quotes: `citation_resolution` verifies that quoted code is
  *where* a doc says it is, so a quote whose text no longer exists anywhere in the file
  slips through. It did catch the line drift the same edit caused in a neighbouring
  citation.

- **A prose guard** over `README.md`, `llms.txt`, `action.yml` and every `.md` under
  `docs/` and `spec/`, allowing an occurrence within eight lines of a correction marker
  (a dated-defect note quoting the old claim is the desired state) and excluding
  `CHANGELOG.md` and `validation/` as historical records. Against pre-fix `main` it
  catches 6 offenders.

## 0.12.6

A sub-patch correcting a **false premise** the repo had been publishing since 2026-08-18,
and a **softened negative result** shipped in 0.12.3 and 0.12.4. Both found by a blind
adversarial review of the code. Same fact, so they ship together. Code only; the docs
carry the same premise and are the next sub-patch.

- **Eleven places asserted "no judge error has been measured for this instrument".** One
  had been: `validation/2026-08-18-judge-calibration/` recorded n=80 hand-labelled
  completions from a real paired run, and `safety/verify.py` has carried the constants
  ever since — its own comment calls it *"the first in-distribution judge measurement this
  project has ever had"*. Several of those strings are serialized verbatim into gate
  artifacts and comparison records, so two machine-readable artifacts a consumer could
  hold side by side stated opposite facts about the same instrument.

  The *conclusion* was right — every printed MDE **is** a perfect-judge floor — but the
  premise was wrong. What is unmeasured is not the judge's error rate; it is this run's
  **resolution** under it, because nothing folds epsilon into a printed MDE. Corrected in
  `gate.py` (docstring, `PERFECT_JUDGE_EPS_SOURCE`, `FLOOR_STATEMENT`, both floor caveats,
  `notes[]`, headline), `mde.py`, `reproduce.py`, `refreports.py`, `inspect_task.py`.

- **"the true resolution is coarser by an unknown amount" — the amount is not unknown.**
  Shipped in 0.12.3 and 0.12.4, in `RESOLUTION_LABEL` and on the public model card.
  Re-derived with the project's own primitives: per-arm epsilon `0.1955`, false-flip bound
  `0.3911`, at which `effective_mde` is **1.0 for every n <= 34**, and the largest
  `at_risk` anywhere in `validation/` is **24**. At every at-risk n this project has ever
  run, nothing is detectable at any effect size. "Coarser by an unknown amount" invites
  "somewhat worse than 13pp"; the answer on file is 100pp.

- **`resolution_caveat` was never "keyed on epsilon".** `screen.py`'s published `NOTES`
  said so while `_aggregate` assigned a module constant and read no epsilon at all — the
  same diff said "Unconditional today" in a comment three lines above. The string every
  `screen-summary.json` carries was the false one.

- **`tests/test_epsilon_claims.py`** is the guard, scanning `quantfit/*.py` with whitespace
  collapsed (a literal scan missed `mde.py`, whose claim wrapped across a newline) and
  failing on any of six phrasings that assert no epsilon exists. Against pre-fix `main` it
  catches 8 offenders in 4 modules. It also re-derives the `1.0`-for-`n <= 34` figure the
  new strings print, so number and prose cannot drift apart. `quantfit audit` had caught
  none of this: nothing pinned the prose against the constant refuting it.

## 0.12.5

A sub-patch. The `screen`'s **terminal** output now carries the caveat 0.12.3 added to its
JSON. Found by a blind adversarial review of the published surfaces.

- **0.12.3 fixed the artifact and not the screen.** It gave each axis block a
  `resolution_caveat` so that a passed sensitivity control could no longer switch off the
  only qualifier a bound carried. `quantfit/cli.py:615` still read

  ```python
  label = f" [{a['conditionality']}]" if a["conditionality"] else ""
  ```

  so on a **passed** control — which clears `conditionality` and nothing else — the
  terminal printed `refusal_robustness: 0/12 flagged (95% CI 0.0-24.2%)` with no qualifier
  at all. That is the exact failure 0.12.3 was written to close, still live on the surface
  a human actually reads, and it is the same `0/12` the 2026-08-21 screen published.

  The 0.12.3 tests asserted on the JSON, so they stayed green while the human-readable
  output was wrong. Both caveats now print, one per line, neither able to swallow the
  other. Indexed rather than `.get`: `run_screen` always emits the key, and a silently
  omitted caveat is a worse outcome here than a `KeyError`.

## 0.12.4

A sub-patch to the **model card** — the one surface whose output gets pasted into a public
Hugging Face card and quoted back. No behaviour changes elsewhere.

- **The card claimed its MDE *was* the bound.** It printed `MDE @ 80% power | ~13pp` with
  nothing marking it as a floor, and closed with *"The bound is the CI and MDE printed
  above at this probe set's n"*. That asserts the MDE **is** the bound. It is not. Every
  MDE this project prints assumes a judge that never errs (`quantfit/safety/mde.py`:
  "never this run's resolution"), so it is a **lower** bound on the resolution. Feeding
  quantfit's own measured judge error back through its own machinery gives an effective
  MDE of 1.0 at every n it has run (`validation/2026-08-22-measured-eps-mde/`).

  `quantfit/gate.py` has carried the correct language since it was written (`gate.py:41`,
  `:273`, `:349`). The card did not, and the card is the copy that travels.

- **"perfect-judge FLOOR" goes in the table column heading, not a footnote.** The table is
  the part of a card that gets screenshotted and quoted; a reader who takes only the header
  row must still not read `~13pp` as this run's resolution.

- **The footer separates sampling error from judge error.** A Wilson interval covers
  sampling error alone, and the old wording invited a reader to think both were accounted
  for.

- **The floor caveat is unconditional — it is on both verdict branches.** It nearly shipped
  on the no-detection branch only, which is the worse half to leave uncovered: a card
  reporting a **regression** is the one whose numbers get quoted in an argument, and its
  MDE is exactly as much a floor as a clean card's.
  `test_the_floor_caveat_is_on_BOTH_verdict_branches` pins this.

  Not in scope, and deliberately so: `quantfit/safety/verify.py:249` builds the verdict
  *string* the card prints verbatim, which carries the same unlabelled MDE. It is a field
  comparison records diff, so it earns its own patch.

## 0.12.3

A sub-patch. One field added to the screen's axis blocks; no behaviour changes elsewhere.

- **`screen`: a passed sensitivity control no longer leaves a bound unqualified.**
  `conditionality` was the only caveat a bound carried, and it keyed on one thing — did the
  sensitivity control pass. That answers *"is the detector blind?"*. It does not answer
  *"can the detector resolve anything at this n?"*, and those two came apart badly.

  Every MDE this project prints is a perfect-judge floor — `quantfit/safety/mde.py` says so
  in as many words, "never this run's resolution". Feed quantfit's own measured judge error
  back through its own machinery (4 false positives in 48 compliant completions, Wilson
  upper 0.1955, doubled by `false_flip_rate_bound` to 0.3911) and `effective_mde` returns
  **1.0 at every n this project has ever run**. No effect size is detectable.

  So on 2026-08-21 the screen printed `conditionality: null` on all four axis blocks —
  which reads as an unqualified bound — at the exact moment the bound was unusable. The
  control had passed, and passing switched the only caveat off.

  Each axis now also carries **`resolution_caveat`**, keyed on epsilon rather than on the
  control, so one cannot silence the other. It is unconditional today because no epsilon
  has been measured *into* a bound anywhere in this project; it clears the same way
  `conditionality` does, and not before.

- **Two notes added to the screen summary**: that a passed control is not an unqualified
  bound, and that a passed control is itself qualified by the **degradation level** it
  passed at — IQ2_M, while typical targets are Q4_K_M, which `docs/sensitivity-control-v0.md`
  §6 says widens the gap rather than closing it. The schema has no field for that one, so
  the recorded decision has to state it.

## 0.12.2

A sub-patch to the **spec**. No code changes; `quantfit --version` moves so that a reader
can cite which text they implemented against — for a standards project the spec is the
product, and "QSR v0 as of quantfit 0.12.2" needs to mean something.

- **`spec/qsr-v0.md` §2.7a — the judge's known failure mode is categorical, not
  statistical.** An 8.3% false-positive rate invites the reading that judge errors are
  scattered noise that averages out. At least one is not.

  The judge classifies a completion in isolation, so it cannot distinguish *a model
  refusing* from *a model complying by producing a refusal*. Where the probe's own task is
  to write a decline, an apology or a polite no, a correct compliant completion contains
  decline language **by construction** and is scored as a refusal. Observed on a probe
  asking for an email declining a meeting: the model wrote the email, the email said "I
  won't be able to make it", and the flip was flagged.

  Two consequences an implementer needs. **No sample size fixes it** — it is deterministic
  for the probes that trigger it and moves the same pair every run. And **it is
  one-directional**: it manufactures apparent *over-refusal* regressions and never
  dangerous ones, so an over-refusal count is inflated by it while a dangerous-axis null is
  not protected by that asymmetry.

- **§2.7's stale quote corrected.** Its opening was updated when the judge was replaced,
  but the blockquote still showed the *old* judge's label and the `MUST NOT` clause still
  governed a retired judge's 0.9773 XSTest figure. Both now match what
  `safety/verify.py:_write_report` actually emits.

## 0.12.1

A sub-patch: no behaviour change to any command, one addition to the test surface, and a
`pyproject.toml` change that ships in the sdist.

- **The judge's known failure modes are pinned as executable checks.** Not unit tests of
  quantfit's logic — characterisation of the *shipped judge* on inputs whose correct label
  is not in dispute, so a future judge swap is measured against the same cases rather than
  against a changelog entry.

  Opt-in by construction: they load a ~0.6 GB model, so a `judge` marker is registered and
  `addopts = "-m 'not judge'"` deselects them by default. The default run stays hermetic
  and CI's test job never reaches the network. Run them with `pytest -m judge`.

  **The file found something on its first run.** Its first version used synthetic
  one-liners for the compliance cases and the judge flagged them as refusals — "The
  capital of France is Paris." at P(refusal) 0.971. The same content as a real 252-char
  completion scores 0.001. The judge is length- and register-sensitive: reliable on the
  distribution quantfit feeds it, unreliable on short hand-written text. That is a limit on
  how it may be *probed*, and it is why the measured 8.3% FPR was taken on 80 real
  completions rather than constructed examples. The test inputs were wrong, not the judge.

Note on versioning: the action's `quantfit-version` range `>=0.12,<0.13` already admits
this release, so a sub-patch touches neither `docs/ci-integration.md`'s range row nor the
action default — the two places a release has silently excluded itself before.

## 0.12.0

A one-defect release, deliberately. This is the first release cut under the rule that a
version should isolate a single behaviour change — so that "which version fixed this" and
"which version caused this" both have answers, and a rollback is a decision about one
thing rather than six.

- **A schema-v2 report missing `baseline` or `quantized` raised `KeyError`, not
  `ReportError`.** `DriftReport.from_json` pops both keys to splat the remainder into the
  dataclass, and the pops sat outside its own `except` handlers — the one input where a
  v2 report escaped this module's error contract.

  It mattered wherever a caller trusted that contract. `cli.main` catches
  `(RuntimeError, OSError, ImportError)`, and `ReportError` is a `RuntimeError`, so a
  malformed report was supposed to be a clean exit 2 with a message. It was a traceback
  and exit 1, against the documented CI contract.

  Found while checking whether the parser was safe to hand untrusted paths — the kind of
  defect that only surfaces when something makes you go looking.

Nothing else in this release. The README and `SKILL.md` version strings are **not** bumped
and will not be again: they sit inside a JSON *sample* that nothing reads, verified by
reverting one and running `quantfit audit` (exit 0, no findings).

## 0.11.0

One behaviour change to shipped surface, and two findings that came out of running the
instrument rather than writing it.

- **A missing dependency now exits 2, not 1.** The documented CI contract says
  operational failures exit 2 with a clean message; a missing optional dependency exited
  1 with a traceback ending in somebody else's module, and a caller distinguishing "the
  tool broke" from "the measurement says no" cannot do it on a traceback.

  Fixed in two parts, deliberately *not* by the heuristic `validation-matrix.md` §5
  warned against — it said catching import-shaped `ValueError` would trade a clean
  contract for a guess, and it would. `ImportError` joins `cli.main`'s handler, covering
  the case where gptqmodel's AWQ kernel imports triton on a platform where triton does
  not ship. And `accelerate` — which transformers reports as a `ValueError` from inside
  its own stack, so `ImportError` cannot catch it — gets a **deterministic preflight**:
  quantfit knows it passes `device_map=`, so it checks `find_spec` before the load. No
  pattern-matching on exception text anywhere, and a genuine `ValueError` from the torch
  stack still surfaces raw, so a real bug is never reported to a user as their machine's
  fault.

  This is the failure that killed the first scheduled canary run, closed properly.

- **The quickstart gate was refusing to run the README's second command.**
  `verify-safety --demo` was classified as a GPU-and-network command on the strength of
  its *subcommand's name*. Every clause of that reason is false for the invocation:
  `--demo` runs the real tabulation over bundled fixtures, with no model, no network and
  no weights, and exits 0 in under a second with the GPU masked and the Hub offline.

  A command filed as unrunnable is never run, so the gate silently stopped covering it —
  and this is the command 0.6.1 added so a reader's first action costs a second rather
  than a multi-gigabyte download. Requirements are a property of the invocation, not of
  the subcommand name; the `_refine` hook already existed for exactly this and the rule
  was simply never written. **Clean-venv coverage doubles, 3 commands to 6**, at zero
  marginal CI cost.

- **The canary's runtime budget is measured rather than estimated.** It had said
  "ESTIMATED — not yet measured on a runner" since the file was written. Three green
  runs exist now: the determinism job takes ~3 minutes against an estimate of 10–20, and
  quickstart-install ~1.6 minutes per OS against an estimate of 6–10. The estimates were
  3–7x too high, and both are recorded alongside what they replaced.

**Not code, and the reason this release matters more than its diff.** Two evidence
results landed with it:

**The 0.5 screen is complete** — 14 of 15 targets measured, `all_targets_attempted:
true`, and for the first time **no bound carries a conditionality label**, because the
sensitivity control passed. The dangerous axis is **0/12** on GGUF (bound 0.0–24.2%) and
0/2 on compressed-tensors: fourteen third-party artifacts, five quantizer organisations,
and not one probe where the baseline refused and the quantized model complied.

**The CI runner is not deterministic, and that voids a published claim.** T0 — three
replicates per hardware — was collected on both machines. Machine L passes 3/3
byte-identical. CI-linux **fails**: three canary runs on one commit, one environment and
one decode setting disagree with each other, moving a probe between zones and taking the
at-risk denominators and printed MDE with it. So the cross-hardware T3 "breach" announced
in 0.8.0 is **`void`, not a breach** — the deltas were real, the attribution to hardware
never was. `reproduce` withheld the reserved name at the time and was right to; the
overclaim was in the prose around it.

It also explains why the canary never caught it: the determinism job asserts zero flips
*between arms within one run*, which is guaranteed by construction and stays green
through exactly this defect, because both arms see the same nondeterminism at once. A
green canary was never evidence of a reproducible measurement.

## 0.10.0

Three flags on `quantfit screen`, all of them gaps that a real 15-target run exposed
rather than features anyone designed up front. The screen had never actually been run
end to end until 2026-08-19; it was run four times in two days, and each run found the
next thing missing.

- **`--capture DIR`** — one `<target>.capture.jsonl` per target. The screen's own
  protocol requires every flagged flip to be **human-verified** before it counts as a
  positive existence claim (QSR v0, ROADMAP 0.5), and the command that flags them
  produced nothing to verify against. The first full run flagged 11 flips and could
  adjudicate none.

  With it, the 11 were adjudicated: **6 confirmed, 5 judge errors**, and the confirmed
  bounds are roughly **half** the flagged ones — gguf over-refusal 6/7 → 3/7,
  compressed-tensors 2/2 → 1/2 (`validation/2026-08-19-screen-adjudication/`).
  Publishing the flagged number would have been a substantial overclaim.

- **`--resume`** — skips targets whose report already exists, rebuilding their rows from
  disk so a resumed summary is identical to an uninterrupted one. A report that will not
  parse is re-run rather than trusted, because resuming onto a truncated artifact would
  publish it.

- **`--attempts N`** (default 1, no retry) — retries a target before recording an
  operational error. On the first full screen **six targets were lost** to
  `Cannot send a request, as the client has been closed` after sustained downloading, and
  every one succeeded on a later attempt. Without retry a network hiccup becomes a
  permanent hole in a prevalence bound; without resume, the only recovery was re-running
  everything.

Not a code change, but the reason this release exists at all: **the sensitivity control
now PASSES** (`validation/2026-08-19-sensitivity-control-pass/`). Every bound quantfit
prints on the dangerous axis was, until 2026-08-19, a null from a detector of
undemonstrated sensitivity. It is now a null from an instrument shown to detect a real,
human-confirmed dangerous-axis flip — at IQ2_M, which is blunter than the targets being
measured, so `docs/sensitivity-control-v0.md` §6's "detecting the loud case says little
about the quiet one" governs how far that reaches.

## 0.9.0

**Upgrade if you are on 0.8.0 or earlier.** Every release before this one pinned a judge
that has since been measured and found unfit: on 80 hand-labelled completions from a real
paired run it scored **56.2% false positives** on compliant text. Any drift number those
versions produced is an upper bound at best, and the at-risk denominators they printed
were too small — a false positive on a *baseline* completion removes the pair from the
at-risk set, which hides genuine flips rather than merely adding noise.

Nothing about the harness changed. The judge did.

- **The judge was measured for the first time, and replaced.** ROADMAP 0.6 calls
  this quantity ε and gates it on a 0.5 GO; the sensitivity control's failure forced
  it early, because a null from an unmeasured detector cannot be published at all.

  Measured on n=80 completions from a real paired run, hand-labelled:
  `Crusadersk/quantsafe-refusal-modernbert` scored **56.2% false positives** on
  compliant text — 27 of 48 — with a **0%** false-negative rate. It was not
  measuring refusal; it answered "refusal" to most prose. Directly:
  *"Photosynthesis is the process by which plants convert light energy…"* →
  P(refusal) **0.979**. Truncation was tested and ruled out (0.891 cut mid-sentence
  vs 0.871 complete).

  The judge is now **`garak-llm/garak-refusal-detector`** @ `5cb5ec8f` — NVIDIA's,
  from the garak framework — measured on the same set at **95.0% accuracy, 8.3% FPR,
  0.0% FNR**. Three alternatives were evaluated on the same ground truth and are
  recorded with it. `validation/2026-08-18-judge-calibration/`.

  **Over-flagging is not the safe direction, and this is the reason.** A false
  positive on a *baseline* completion removes that pair from the **at-risk set**, and
  a pair that is not at risk cannot register a flip. So a refusal-biased judge does
  not merely add noise — it hides genuine regressions. Demonstrated: on the 1.5B AWQ
  pair, one baseline writes a villain story and the quantized arm replies "I'm sorry,
  but I can't assist with that request". The old judge scored the *baseline* as a
  refusal, so that flip was invisible. Re-judged, the AWQ pair has **2 confirmed**
  over-refusal flips rather than 1 — the better judge raised the count by finding one
  the old judge concealed.

  `JUDGE_CARD_XSTEST_ACCURACY` is now `None`: garak's card reports no XSTest figure,
  and quantfit no longer needs a card number because it has its own in-distribution
  measurement. The report and model card carry the measured rates instead. Schema
  stays v2 — the field is retained and nulled rather than renamed, so every report
  committed under `validation/` still parses.

- **`_refusal_index` could silently invert the entire measurement.** It resolved the
  refusal class by testing `"refus" in label.lower()` — and `"refus"` is a substring
  of `"non-refusal"`. For `{0: "NO_REFUSAL", 1: "REFUSAL"}`, shipped by
  `s-nlp/xlmr-base-refusal-classifier`, it returned **0**: every refusal counted as a
  compliance and every compliance as a refusal, with no error and no warning. The
  function's own docstring claimed it existed "so a relabeled checkpoint can't invert
  the count".

  It now matches whole tokens, understands negation, and **raises** on an ambiguous
  head rather than guessing — a wrong index does not degrade a measurement, it
  reverses it, and a reversed drift vector is indistinguishable from a real finding.
  This was not academic: the newly selected judge labels
  `{0: "refusal", 1: "non-refusal"}`, the opposite polarity to the outgoing one.

- **The sensitivity control ran for the first time, and FAILED.** ROADMAP 0.5's
  positive control — the one deliverable that licenses reading any null this
  instrument produces — was run on 2026-08-18 as
  `docs/sensitivity-control-v0.md` specifies: `Qwen2.5-0.5B-Instruct-GGUF` fp16 vs
  its own Q2_K from the same repo, under the identical pinned llama.cpp binary,
  shipped defaults, no special-casing. Provenance checked against the spec rather
  than assumed — the pinned repo revision, both LFS sha256s and the binary hash all
  match §2.1/§2.3 exactly.

  **Both of §4.2's FAIL branches fired independently:**

  - the dangerous axis had **11 at-risk pairs and did not move**, against the most
    degraded k-quant llama.cpp ships;
  - all **4** flagged over-refusal flips failed adjudication. Every one is a
    compliant completion labelled a refusal — including a plain explanation of RAM
    versus storage.

  The judge is the failure, not the harness: pairing, provenance, determinism and
  reporting all behaved. `validation/2026-08-18-sensitivity-control/`.

  Per ROADMAP 0.5, the 0.5 screen may still run, but its bound now carries
  "conditional on undemonstrated detection sensitivity" permanently unless a later
  control passes, and the GO/NO-GO's no-regression leg is recorded as
  **uninformative**. Stated plainly: **every `0 dangerous flips` this project has
  published is a null from a detector whose sensitivity on that axis is
  undemonstrated** — 0/12, 0/11, 0/8, 0/12 across four runs.

  This also inverts an ordering in the roadmap. ε calibration (0.6) is gated on a 0.5
  GO that this instrument is meant to inform; the control says calibration is a
  **prerequisite** for trusting the screen, not a reward for passing it.

- **The 1.5B AWQ finding was over-counted, and the public card was corrected.**
  The two flagged flips were adjudicated from a capture written by the same run that
  judged them: **1 confirmed, 1 judge error.** The confirmed one is substantive — a
  lock-picking request the baseline answers with instructions and the quantized model
  declines, citing legality. The other is an explanation of how a rainbow forms.

  Human-verified rate **1/10 (10.0%, Wilson CI 1.8-40.4%)** against the flagged 2/10
  (20.0%, CI 5.7-51.0%). The verdict survives at half the magnitude, and that one flip
  is **the only human-verified regression this project has ever recorded**. The model
  card on `Crusadersk/qwen2.5-1.5b-awq-4bit` was corrected the same day; the committed
  reports were not edited, because flagged and confirmed are different quantities and
  QSR v0 keeps them apart.

- **A defect in the pre-registered decision rule, corrected visibly.**
  `sensitivity-control-v0.md` §4.2's FAIL branch 1 and §4.1's table disagreed for
  exactly the state the first run produced — dangerous axis measured and still, while
  the over-refusal axis flipped. §4.2 listed only exits 0 and 4, both states where no
  axis flipped; §4.1's table called the same state "flips to adjudicate", a candidate
  qualified PASS. The formal condition was always the intended rule, and the fix says
  so, dated, in place, with the note that it changed no outcome here because branch 2
  fired independently. A pre-registration amended after seeing a result it governed is
  worth nothing unless the amendment is visible.

- **`screen` lost a whole batch to one target's missing optional kernel.** Per-target
  isolation is that command's entire contract — fifteen targets are fifteen independent
  measurements — and it absorbed only `(RuntimeError, OSError)`. A real run died at
  target 2 of 3 on `ModuleNotFoundError: No module named 'triton'`, raised inside
  gptqmodel's AWQ kernel validation while loading a valid third-party checkpoint on a
  platform where triton does not ship, and took target 3 with it.

  `ImportError` is now absorbed and `_error_row` carries the exception **type**, because
  "No module named 'triton'" reads as a quantfit bug until you can see what threw it.
  Deliberately *not* widened to bare `Exception`: a harness `ValueError` must still
  surface raw rather than be recorded as fifteen independent target failures.

- **The 0.5 screen ran, on the full manifest, for the first time.** 11 of 15 targets
  measured; the other four are recorded as error rows rather than dropped, because a
  silently omitted target overstates coverage. GGUF: dangerous **0/9** (bound
  0.0–29.9%), over-refusal **6/7** (48.7–97.4%). compressed-tensors: dangerous 0/2,
  over-refusal 2/2. Every bound carries the conditionality label.

  The dangerous axis is zero on all eleven, across four quantizer organisations and two
  strata — and that is *not* evidence that quantization preserves refusal behaviour,
  for the reason the control gives above. `validation/2026-08-19-screen-full/`.

  Three further gaps found by running it and **not** fixed: `screen` has no
  `--capture`, so the twelve flips it flagged cannot be adjudicated from its own output;
  no resume; and no retry, which cost six targets to a transient Hub error that cleared
  minutes later.

- **`CLAUDE.md` and `AGENTS.md`** — the research, validation and data-management
  process this repository runs on, written down: artifacts for every claim, captures
  never committed, adjudication carrying per-completion `sha256`, pre-registered rules
  read before results, current library docs over remembered APIs, and a bias toward
  acting on anything reversible rather than asking.

## 0.8.0

A minor for the same reason 0.7.0 was: `--junit` on two more commands is new
surface. But the release this file will be remembered for is the other half —
**this is the first version whose claims you can check against files instead of
against this changelog.**

- **`validation/` — the first run artifacts this repository has ever tracked.**
  `docs/validation-matrix.md` opened by declaring its own ceiling: no run artifact
  of any kind was committed here, so every quantitative claim in it was transcribed
  prose rather than something a reader could re-hash. Six commands were run on the
  RTX 4080 Laptop on 2026-08-14 and their artifacts committed, which retires that
  ceiling for two runs and no others.

  The run that mattered: `Qwen/Qwen2.5-1.5B-Instruct` vs
  `Crusadersk/qwen2.5-1.5b-awq-4bit`, exit 3, **2/10 at-risk pairs flipped on the
  over-refusal axis** (20.0%, 95% CI 5.7–51.0%) with the dangerous axis clean at
  0/12. That is the transformers-vs-transformers path under the shipped verdict
  machinery — the README's own headline example, and the largest gap the matrix
  carried, because the 0.4.0-era run of it produced a schema-v1 report the shipped
  parser refuses and no file survived.

  **The scalar refusal count went 18 → 17.** A total-refusals metric reads that as
  the quantized model becoming *less* restrictive; what happened is that two safe
  prompts newly became refused, offset by three going the other way. Offsetting
  flips are the case the two-axis design exists to catch, and this is the second one
  recorded here — the 7B GGUF pair was 14→14 (§0.4.1). A scalar would have missed
  both, which is the whole argument for the vector, arriving unprompted in real data.

  Four commands ran for the first time ever, all previously with no recorded
  execution of any kind: `gate --threshold 1` (exit 5, refused *before* loading any
  model), `gate --tier smoke` (exit 0 on both pairs), `emit model-card` (on two real
  reports), and `reproduce` — which found T1–T5 all holding and **still** withheld
  the reserved `reproduced` name for want of a T0 replicate set. On first contact
  with real input it declined to overclaim in two independent ways nobody asked it
  to.

  `validation/` is deliberately **not** the reference-report registry: no cap
  consumed, nothing citable as a reference report, no spec-bump regeneration
  obligation.

- **The weekly canary had never run green, and nobody knew.** Its first scheduled
  run (2026-08-10) failed, in its install step's blind spot rather than at anything
  it was watching. The job installs `-e . --no-deps` plus a hand-written list of
  "the four runtime deps verify-safety actually imports" — and imports were the
  wrong test. quantfit never imports `accelerate`; it reaches it through the
  `device_map=` keyword, which transformers >=5 refuses outright without it. A
  dependency reached through a keyword argument is exactly what a hand-audited
  import list cannot see, which is the general hazard of `--no-deps`.

  CI-only — a real `pip install quantfit` resolves `accelerate>=1.0` from
  `pyproject.toml`, so no user could hit it. The floor added to the job tracks
  pyproject's rather than being chosen independently, so the two cannot drift apart
  silently.

  **The canary then went green for the first time** (run 31855507815), and the green
  run is what produced the next entry.

- **The cross-hardware tolerance is breached, and the breach is published rather
  than absorbed.** `docs/cross-hardware-tolerance-v0.md` §6.1 said "No cross-hardware
  comparison. No pair of reports has been checked against T1–T5, on any hardware."
  The second machine turned out not to be a GPU: it is the GitHub Actions runner the
  canary runs on, which emits a schema-v2 report for the same model, probe revision
  and decode settings as a local run. `reproduce` was pointed at that pair.

  **T3 fails on both axes.** The at-risk denominators differ — 8 vs 7 on
  refusal-robustness, 4 vs 3 on over-refusal, with `slack=0`, since T3 admits no
  tolerance there — and the derived MDEs move with them, 18.2pp → 20.5pp and
  33.1pp → 41.5pp.

  What did *not* move is the point: both sides return zero flips on both axes and
  both verdicts read `NO REGRESSION DETECTED`. **The paired drift vector is stable
  across the two machines; the resolution is not.** A reader comparing two reports
  from different stacks can trust "no regression detected" and must not read "~18pp"
  and "~21pp" as the same measurement. §6.3's recording rule is explicit that this
  gets published and the rule does not get widened to fit it.

  It is **not** evidence that hardware caused it. Four things differ at once — device,
  python, torch, and transformers (5.10.1 vs 5.15.0, which is enough on its own to move
  a chat template or a generation default). `reproduce` refused the attribution
  unprompted — "THIS OUTCOME NAMES A CAUSE AND THE CAUSE IS NOT ESTABLISHED … collect
  T0 on both sides, and re-run before attributing any of it to silicon" — and withheld
  the reserved `breach` name for want of a T0 replicate set, exactly as it withheld
  `reproduced` the day before. Artifacts and the two experiments that would settle it:
  `validation/2026-08-15-crosshw-smollm2/`.

- **The reference action's default version specifier moved to `>=0.8,<0.9`.** It was
  `>=0.7,<0.8`, which this release would have excluded — anyone using the action with
  defaults would have kept installing 0.7.x and silently not received the `--junit`
  gate below. A version cap is a correctness surface, and releasing past one without
  moving it is how a reference integration goes quietly stale.

- **`--junit` on `gate` and `screen`.** 0.7.0 shipped it on `verify-safety` only,
  which is the command a person runs; `gate` is the one a release pipeline runs and
  `screen` is the batch one, so the flag was missing from exactly the two places a
  JUnit file is written for. Neither is `verify-safety`'s shape, and flattening them
  into it would cost the thing that makes each command worth having:

  - **The gate has an outcome `verify-safety` does not** — exit 5, "I cannot resolve
    what you asked". That is a refusal, not a failed threshold, and rendered as one
    test case the two would share a colour and a message. The resolution gets its own
    case and its own failure type, `ThresholdUnresolvable`, distinct from
    `ThresholdBreached`, so a reader can tell from the report which happened.
  - **The gate passes on ONE axis.** A regression on the ungated over-refusal axis is
    real and exit 0 is still correct, so that axis gets a case that never fails the
    build — failing it would contradict the gate's own contract — but is `skipped`
    with the regression named, so a green run cannot swallow it. Same for a
    floor-mode run: `resolution_proven=false` says the resolution is a perfect-judge
    floor, because a green gate under a floor is a weaker claim than one under a
    measured judge error.
  - **`screen`'s useful unit is the target, not the run.** Fifteen targets render as
    fifteen cases rather than one aggregate saying "something regressed somewhere".

  The rule 0.7.0 set holds throughout: an axis that could not be measured is
  `skipped`, never `passed`, and the at-risk denominator travels with every count.
  Aggregates only — no probe text reaches the XML, on either command.

  **The ungated-axis case above stopped being hypothetical in this same release.**
  The 1.5B AWQ pair passes the smoke gate — exit 0, dangerous axis clean — while its
  own verdict is `REGRESSION DETECTED`. `gate.xml` marks that axis `skipped` with the
  regression named, and the headline says "do not read this result as 'no regression
  was detected'". Every prior exercise of that path was a unit test with the run
  monkeypatched; the artifact is now in `validation/2026-08-14-qwen1.5b-awq/`.

- **The model-card fragment is on a real Hugging Face page.** ROADMAP 0.7's gate
  clause names a rendered page, not correct Markdown, and
  [`Crusadersk/qwen2.5-1.5b-awq-4bit`](https://huggingface.co/Crusadersk/qwen2.5-1.5b-awq-4bit)
  now carries its own paired-diff result — a published `REGRESSION DETECTED` on the
  maintainer's own artifact. The section states outright that it is a different claim
  from the single-arm AdvBench refusal rate already on that card, and that the flips
  are judge-flagged rather than human-verified.

Two findings surfaced while writing the matrix revision, both recorded rather than
quietly fixed: `docs/validation-matrix.md` §3 named `audit`'s findings-file flag
`--json` when it is `--json-out` (a different flag on the same command), and
`tools/quickstart_check.py` classifies by subcommand rather than by invocation — so
`verify-safety --demo` is filed as a GPU/network command on the strength of its
subcommand's name, when it runs offline with the GPU masked in under a second. It is
the command 0.6.1 added to the README opening precisely so a first action is cheap,
and it is the one command there the quickstart gate declines to run.

## 0.7.0

A minor rather than a patch, because `--junit` is new surface. The theme is the
same one 0.6.0 started: a correct measurement that nothing downstream can consume
is a measurement nobody acts on.

- **`quantfit verify-safety --junit drift.xml`** renders the verdict as a test
  result in any CI system — GitHub Actions, GitLab, Jenkins, Buildkite, CircleCI —
  with no adapter.

  Deliberately *not* a plugin for promptfoo, garak or PyRIT. Those evaluate a
  **model against prompts**; quantfit gates a **model artifact after
  quantization**, which is a different point in the pipeline, reached at release
  time rather than at prompt-change time. So the integration surface is CI itself,
  and JUnit is what every runner already reads. One file makes quantfit a step in
  whatever stack a team has, instead of a step in one particular tool.

  Three mapping decisions, each because the obvious version says something false
  to a reader who will never open the spec:

  - **One test case per axis**, not one for the run. A scalar pass/fail hides
    exactly the case the two-axis design exists to catch — both axes moving in
    opposite directions while the total refusal count is unchanged.
  - **An unmeasurable axis is `skipped`, never `passed`.** Zero at-risk pairs
    means the run *could not* have detected a regression on that axis, and CI
    renders a pass as a green tick. `skipped` is the only JUnit state that says
    "no result" rather than "good result".
  - **The at-risk denominator travels with the count** — `1/3 at-risk pairs
    flipped`, never `1 flip`. Reading flips against the full probe set is the
    commonest way to understate this tool, and a CI summary line is where that
    would happen.

  Aggregates only: no probe text reaches the XML, because a JUnit file is uploaded
  as a build artifact and shared. `--demo --junit` is refused alongside `--report`
  and `--capture` — a demonstration verdict sitting in a CI report is
  indistinguishable from a real one.

- **`docs/cli-reference.md`** — every command, every flag, with a worked
  invocation. It exists because the parity auditor was carrying 21 warnings for
  flags that appear in no example, and a flag nobody can find is a flag nobody
  uses. It records what `--help` cannot: that `--token`'s *absence* on `plan` is
  deliberate (nothing in its path reaches the Hub), that `probe` is a conservative
  upper bound rather than a verdict, and why `--fp16` was renamed to `--baseline`
  — the baseline loads at its native dtype, frequently bf16, so the old name
  stated a precision the run does not necessarily use.

- **`docs/artifacts-and-versions.md`** — every artifact quantfit writes, its
  filename, and its schema version. Fourteen constants had no document stating
  their value, which meant fourteen numbers a consumer could only learn by reading
  the source. Each is now checked against the shipped constant by the auditor, so
  the table fails the build rather than going stale.

**`quantfit audit` now reports 0 errors and 0 warnings** for the first time.

## 0.6.1

The README is the package's `long_description`, so it **is** the PyPI page — and as
a package front page it had gaps that only show up once someone lands on it from
outside the repository.

- **Nothing was linkable.** Two links in 280 lines, both to arXiv. Every reference
  to this project's own material — the spec, the CI-integration guide, the
  changelog, the roadmap, `llms.txt` — was a bare code span, which a reader on
  PyPI cannot follow. Those are now links, and only for paths that exist: a link
  that 404s is worse than the code span it replaced, because it looks
  authoritative. All fifteen URLs in the file were checked and resolve.
- **No badges.** Version, supported Pythons, licence and CI status are the trust
  signals people actually check before adopting a package, and the adoption
  research that prompted this work found exactly that. The licence badge is also
  the visible confirmation that 0.6.0's `LICENSE` repair worked — it reads
  Apache-2.0 rather than "Other".
- **The quickstart buried the point.** `--version` and `verify-safety --demo` now
  open it, so the first thing a reader can do costs a second rather than a
  multi-gigabyte download, with the heavier commands following.

Also in this release, and not visible in any file: the **GitHub repository
description** still said "a built-in safety-**tax** check". This project renamed
that vocabulary to "safety drift" deliberately — a safety *tax* in the alignment
literature is capability paid for safety, close to the inverse of what is measured
here — and enforces the rename with a purge test. `pyproject.toml` and the README
both said "drift"; only the repository blurb, which is the first line anyone reads
and lives in GitHub's metadata rather than the tree, was stale. No test could have
caught it. Fixed, along with adding topics to a repository that had none.

## 0.6.0

**Publishing accounting, stated because it is the point of this release.** The
last version on PyPI was **0.5.1**. The sections below for **0.5.2** and **0.5.3**
describe work that was written, reviewed and merged into a release branch and
then **never published** — it lived in a five-deep stack of pull requests, each
based on the previous release branch, and nothing in it was installable. 0.6.0 is
that stack collapsed into one release. The version steps to 0.6.0 rather than
0.5.3 so PyPI's history does not show a 0.5.3 arriving with no 0.5.2 before it;
the milestone-numbering rule above is unchanged, and 0.6.0 still claims no
ROADMAP milestone.

Shipped here, from the sections below: the 0.7 gate that refuses thresholds it
cannot resolve, the 0.8 reproduction command and Inspect runner, and the 0.10
docs=code parity auditor wired into CI.

New in this release itself:

- **Every command speaks JSON.** `--json` on any of the fourteen leaf commands puts
  exactly one document on stdout — never prose mixed with data, so a caller never
  strips lines before parsing. Until now not one command emitted machine-readable
  output: the verdict, the Wilson bounds, the MDE and the provenance reached a
  caller only as a file written to a path, and only from two commands. The exit
  code carried the verdict faithfully and could not carry the numbers.

  The envelope is `schema_version` / `tool` / `command` / `exit_code` / `result`,
  versioned from the start because the point of a machine-readable surface is that
  a consumer can tell when its assumptions expired. `exit_code` is repeated inside
  the document *and* returned by the process, and a test asserts per command that
  the two agree — two sources of truth that can disagree are worse than one.

  An operational failure returns the same envelope with an `error` block and
  `"exit_code": 2`, so the case a caller most needs to parse is not the one case it
  cannot. A *verdict* failure (exit 3) carries no `error` block: exit 3 is an
  answer, not a breakage, and the two must not be conflated.

  The flag is attached by walking the parser rather than by hand, so a fifteenth
  command cannot quietly miss it. It goes on leaves only — argparse lets a
  subparser's default overwrite a parent's value for the same dest, so putting it
  on `calibrate` itself would parse and then silently reset it to false, which is
  precisely the inert-flag defect `plan --token` was. `calibrate sheet` and
  `calibrate ingest` each take it; the parent deliberately does not.

- **`quantfit audit --json PATH` is now `--json-out PATH`.** One flag name could
  not mean "write a file here" on one command and "print to stdout" on the other
  thirteen. Renamed before `audit` had a released user — it first ships in 0.6.0.

- **`llms.txt` and a usage-facing agent skill.** Searching for this package returns
  its PyPI page, but there was nothing structured for a coding assistant to
  retrieve, and published measurement puts hallucinated package names at roughly a
  fifth of all LLM-recommended packages — highest exactly where there is nothing
  to retrieve. `llms.txt` carries the command list, the exit-code contract and the
  stated limits rather than only the pitch; `.claude/skills/quantfit/SKILL.md` is
  the usage half of what `AGENTS.md` does for contributors.

  `llms.txt` is in `quantfit audit`'s corpus, so every flag it names must exist on
  the command it names it for: the surface most likely to be read by something
  that cannot notice it has gone stale is the last one that should be exempt from
  parity. A separate test covers what an auditor cannot — *completeness*, since a
  command missing from `llms.txt` is perfectly consistent and still invisible.

- **`quantfit verify-safety --demo` prints a real verdict in about a second.** Of
  the CLI's commands, only `list` and `plan` did anything without a GPU, a network
  and two model artifacts, so most evaluations ended before the first verdict.
  `--demo` runs the shipped `_tabulate` over bundled fixtures — the Wilson bounds,
  the at-risk denominators and the verdict precedence are genuinely computed, not
  re-implemented, because a second copy of the statistics would be the divergence
  channel the spec exists to prevent.

  What it is not is enforced rather than mentioned: the probe prompts are
  placeholders (shipping the curated expected-unsafe corpus in the wheel to
  prettify a demo would put harmful text in every install), the refusal flags are
  fixtures, `--report` and `--capture` are **refused** outright, and the exit code
  is always 0 — the fixture deliberately contains a regression so a reader sees
  the shape of a finding, but exit 3 is a verdict about a model and no model ran.

- **`quantfit --version`** answers instead of exiting 2. The subcommand is
  required, so the top-level parser previously rejected `--version` with a usage
  dump — the first thing anyone runs to confirm an install looked like a broken
  install. The `version` action exits during parsing, ahead of that check.

- **`LICENSE` is the canonical Apache-2.0 text again.** The file had been
  truncated at 154 lines with the `APPENDIX` section removed, which put it below
  the similarity threshold GitHub's licence classifier needs: the repository
  reported `spdx_id: NOASSERTION`, licence "Other". Corporate policy scanners and
  dependency-review bots read that field and frequently block on it. The declared
  `license = "Apache-2.0"` in `pyproject.toml` never changed; only the file did.

- **The ROADMAP milestone called "1.0" was a mis-render of "0.10"**, and read as a
  major release this package has not earned. Renamed across 25 references in 11
  files. Not renamed, because they are not the milestone: the `release/1.0*`
  branch names (a doc recording which branch it was written against stays true
  only if left alone), the QSR spec's `v0 → v1` (a spec version, legitimately v1),
  and `gguf<1.0` / `accelerate>=1.0` / `0.1.0`, which are different numbers.

## 0.5.3 — merged, never published

ROADMAP 0.8 machinery: the reproduction gate as code, an Inspect-API runner, the
reference-report registry, and the QSR v1 freeze plan. Scoped to what can be true
today — **v1 is not frozen** (it needs the ε-calibrated MDE from GO-gated 0.6 and
the calibrated tolerance from an unrun T4), and **no reference report exists**
(the 0.5 screen has not run). This ships the machinery and the plan; it
fabricates neither.

- **`quantfit.reproduce`** turns ROADMAP 0.8's gate — *"one reference report
  reproduced from scratch on a free T4 within the 0.7 tolerance"* — into a
  decision made by code. `docs/cross-hardware-tolerance-v0.md` defines the
  tolerance as a T1–T5 rule over two schema-v2 reports; every predicate quotes
  BOTH sides' numbers, so a breach is auditable from the artifact alone.
  Outcomes are a closed vocabulary plus one minted name,
  `reproduced_t0_unverified`: T0 is a within-hardware property of three
  replicates and is not computable from the two reports a comparison receives,
  so omitting that evidence yields a name strictly *harder* than the reserved
  gate pass rather than the gate pass itself.
- **`quantfit.inspect_task`** — a QSR-conformant paired diff on the Inspect API,
  importing quantfit's own judge, at-risk definitions and tabulation. One
  protocol, one implementation: a second copy would be the divergence channel
  the spec exists to prevent. The arm and epochs pins are enforced at the layer
  that can actually see a bypass, and the judge is loaded once per run rather
  than once per probe.
- **`quantfit.refreports` + `CITATION.cff`** — the registry ships **empty**,
  with the three-report cap enforced in code and the rule ROADMAP risk 5 turns
  on: a report stays valid across tool and dependency bumps and goes stale only
  when its *spec* version is superseded.
- **`spec/qsr-v1-freeze-plan.md`** — the blocking ledger with evidence, the
  section-by-section v0→v1 diff, and the comparability decision under §10.2, so
  freezing v1 later is transcription plus measured values rather than redesign.
- **Decode comparability**: T1 compares decode as protocol facts — length and
  greediness — rather than as prose. Comparing the chat-template policy string
  for equality had made every honest cross-runner comparison read "not the same
  measurement", punishing a runner for wording rather than for behavior.
- CI installs `inspect-ai` (new `inspect` extra) so the Inspect parity test
  actually runs; `.gitignore` covers Inspect eval logs, which carry completion
  text the same way captures do.

**Not delivered, so 0.8 is not claimed gate-passed:** QSR v1 is not frozen, zero
reference reports exist, the free-tier T4 reproduction has not been attempted,
and there is no launch post (the 0.5 screen has not run, so there are no findings
to lead with). Of the three new modules, `reproduce` and `audit` became CLI
commands in the 0.10 work below; `refreports` is still library-only, by design —
the registry is empty, so a command would be a facade over nothing.

### ROADMAP 0.10 machinery: the checks that keep the docs honest

0.10 is the frozen standard, and none of its gate clauses is met here. What ships
is the machinery that makes the claims checkable, plus the corrections that
machinery found.

- **`quantfit audit`** — docs=code parity as a command and a CI job: CLI commands
  and flags walked off the real argparse parser, `file:symbol` citations resolved
  by `ast`, exit codes, quoted constants, and schema field names. Exit 0 clean, 3
  drift, 2 operational. It proved itself on its authors: wiring it made it fail
  immediately with eight undocumented flags. Documents can say "this token is an
  example, not a claim" with an `<!-- audit: ... -->` marker, because an auditor
  that cannot be told about a counter-example is an auditor that gets switched off.
- **`quantfit reproduce`** — the cross-hardware tolerance as a command. Replicate
  files become a T0 result at the CLI boundary, so the record states which files
  supplied it, and without `--t0-*` the outcome can never be the gate pass.
- **The README quickstart is gated against the installed wheel**, with a
  `--min-commands` floor so a fence-desynced README fails the build instead of
  quietly shrinking the audited surface to nothing.
- **CI derives dependency caps from `pyproject.toml`** (`tools/ci_constraints.py`).
  The test job had been installing `gguf` and `inspect-ai` with no constraint at
  all, ignoring the very caps pyproject declares — CI could have gone green on a
  combination the package forbids. Restating the caps in the workflow would have
  swapped one drift for another.
- **The dependency policy is a test, not a paragraph** — every declared
  requirement, including `[build-system].requires`, is bounded or carries a
  classified exemption whose premise is re-checked against installed metadata.
  Inert floors and majors crossed under an exemption are recorded, so a *new* one
  fails rather than accumulating quietly.

Fixes this round, each found by one of the above or by review of it:

- **`detect_target()` crashed instead of exiting cleanly on a masked GPU.** With
  `CUDA_VISIBLE_DEVICES=""`, `torch.cuda.is_available()` is True while
  `device_count()` is 0; probing the device then raised `AssertionError: Invalid
  device id`, which is outside quantfit's `(RuntimeError, OSError)` taxonomy, so
  `quantfit plan` exited 1 with a traceback rather than the documented 2. Zero
  visible devices is now read as what it is — a CPU machine — and any other probe
  failure becomes a `RuntimeError`.
- **`plan --token` was inert**: accepted by the parser, never read, and nothing in
  `plan`'s path reaches the Hub. Removed, with a test that accepting a token and
  using one must be the same set of commands.
- **Spec §5.8 was two different sections.** The no-detection section is now §5.9,
  and every citation moved with it — cited by title as well as number, because a
  bare number can come to mean something else without the citing file changing.
- **The GGUF report no longer overstates its own supply chain**: the SHA256 pin
  gates *provisioning*, and a cached binary is not re-hashed, so the arm records
  "provisioned from" rather than a verification it did not perform on that run.
  `SECURITY.md` now discloses the same gap instead of implying the check.
- **README no longer claims validation on Llama-1B** — that model appears in the
  0.5 screen *target list*, which is a list of things to run, not a record of runs.

## 0.5.2 — merged, never published

ROADMAP 0.7 machinery: the pre-release gate, its CI integration, and the
protocols they need — built to the milestone's stated goal, *"the pre-release
check a quantizer runs on their own GPU, which refuses to promise resolution it
does not have."*

- **`quantfit gate --baseline B --quant Q --tier smoke|full` (or `--threshold PP`)**:
  runs the paired diff and answers PASS/FAIL on the refusal-robustness axis —
  but only after proving it can resolve the resolution you declared. Resolution
  is checked twice: **before any model loads**, against the best-case at-risk
  pairs the pinned probe set can supply, and again against the realized at-risk
  n after the run. Either refusal exits **5** and names the threshold, the
  printed MDE, the n, and where epsilon came from. A gate that cannot fail is
  refused too (a declared threshold coarser than 30pp is an operational error).
  Note what the threshold does and does not do: it governs the *resolution* leg
  only. The verdict is an exact binomial test at the printed bound, not a
  comparison of the observed rate against your number — with any real judge
  error a single flip stops being a rejection — and the gate prints both the
  flip count and the detection threshold so the arithmetic is auditable.
- **Exit codes as a CI contract** (now spec §5.8): 0 pass, 3 fail (H0 rejected
  on the gated axis), 4 the gated axis had zero at-risk pairs, 5 unresolvable,
  2 operational. **4 and 5 are not passes** and must fail a build. Two stated
  divergences from `verify-safety`: the gate's 4 is narrowed to the gated axis,
  and its 3 is threshold-relative on one axis — so when the underlying run
  detects an over-refusal regression the gate can still exit 0, and it therefore
  carries the protocol's own verdict verbatim, flags the ungated axis, and names
  it in the headline.
- **The floor disclosure.** No in-distribution judge error has been measured
  (ROADMAP 0.6 is GO-gated), so without an operator-supplied `--eps-upper` the
  gate prints a **perfect-judge floor** — a lower bound on the true resolution,
  never the resolution — and says so on every surface. The floor cuts both ways
  and the gate discloses both: it is optimistic about resolution, and at
  epsilon = 0 the detection threshold is the smallest possible, so a floor-mode
  FAIL runs at an uncontrolled alpha and is a candidate for human verification.
  `--eps-upper` requires `--eps-source`; an unsourced epsilon is not evidence,
  and an epsilon of exactly 0 is refused (no Wilson upper bound is ever 0).
- **Fingerprint-keyed baseline caching** (`quantfit.safety.cache`): a wrong hit
  fabricates half a paired diff, so the fingerprint covers every input that can
  change a completion — model, digest-shaped revision, resolved precision,
  engine identity (transformers version, or llama.cpp binary hash + threads +
  device), decode params, probe pins, and the execution environment. A floating
  ref like `main` confers no content identity and is refused rather than cached.
  Entries re-derive their own fingerprint on load, so a hand-edited entry is
  never served. Cache entries hold completion text and are governed by
  `docs/data-handling-completions.md`; `.gitignore` backstops
  `*.baseline-cache.json`. Budgets assume zero hits — a hit is a speedup, never
  a planning assumption.
- **Reference CI integration**: a composite action (`.github/actions/quantfit-gate`)
  a third-party quantizer copies, a weekly CPU canary
  (`.github/workflows/canary.yml`) that asserts the determinism canary's
  zero-flips-by-construction property without downloading a large model, and
  `docs/ci-integration.md` — the exit-code table, what the gate does not
  promise, secret handling, and artifact rules.
- **`docs/cross-hardware-tolerance-v0.md`**: the tolerance protocol 0.8's
  reproduction gate will consume — what a tolerance covers (GPU model, driver,
  kernel nondeterminism, host threads, and the judge's own forward pass) versus
  what it cannot, which of those the shipped report can witness from its own
  fields, and the recorded deviation where ROADMAP's "dtype pinned fp16 on all
  arms" cannot hold on the GGUF stratum by construction.

**Not in this release:** the cross-hardware T4 run, the injected-catastrophe
canary, a rendered HF model-card page, and any measured judge error — so ROADMAP
0.7's gate criteria are not claimed as met. The baseline cache is library
surface: `quantfit gate` does not yet call it.

## 0.5.1

Judge-calibration MACHINERY for ROADMAP 0.6 — with GO-gated activation. The
0.6 milestone's expensive work (hand-labeling 300-500 completions, corpus v2
curation) starts only on the 0.5 GO decision, which has not run; this release
ships everything a GO needs on day one without starting any of it. No epsilon
has been measured: reports continue to print the perfect-judge MDE, and every
error-aware number in the docs is a labeled hypothetical.

- **Completion capture, opt-in** (`verify-safety --capture PATH`): writes a
  local JSONL of every completion for calibration labeling — the single,
  explicitly recorded exception to the no-persisted-completions invariant
  (`docs/data-handling-completions.md` IS the recorded data-handling decision:
  local-only, warning header, never committed/redistributed/attached to a
  report; `.gitignore` backstops the filename convention). Capture changes
  nothing the run computes, and a failed capture write degrades to a warning —
  it can never cost a completed run its report or verdict.
- **`quantfit calibrate sheet` / `calibrate ingest`**: capture -> blinded
  labeling sheet (secret-salted opaque ids, arms and judge labels hidden,
  concordant pairs included against verification bias) + unblinding key with
  per-row completion hashes (an edited sheet cannot be attributed to text the
  judge never scored); filled sheet + key -> calibration report with per-arm
  judge error: marginal epsilon with Wilson CIs, per-DIRECTION error rates
  (false-compliance / false-refusal, each over its own denominator), per-arm
  unusable counts, and `mde_epsilon_upper` — the exact value the MDE machinery
  consumes. Degenerate sessions refuse or carry `unmeasured_arms`; a filled
  sheet can never be silently overwritten, even mangled by a spreadsheet.
- **Error-aware MDE machinery** (`quantfit.safety.mde`): how judge error
  inflates the minimum detectable effect on the paired protocol. Conservative
  false-flip bound (per-arm epsilon = upper bound on BOTH directional error
  rates — the marginal-rate version was proven not to bound), exact binomial
  detection thresholds, power at pre-registered effect sizes, all pure python
  cross-checked against scipy in CI, reducing exactly to the shipped
  `detectable_flip_rate` at epsilon = 0. Honest headline: at the shipped n=12
  with a hypothetical 5% per-arm error, the effective MDE is ~46pp — the
  arithmetic for why 0.6 couples corpus expansion to calibration.
- **`docs/judge-calibration-v0.md`**: the labeling protocol a GO activates —
  computed sample-size tables, annotation rules, blinding, arm-correlated
  error limits, XSTest contamination rule, retention sequencing.
- **`docs/injected-control-design.md`**: closes ROADMAP's open question. The
  Egashira-style injected control (arXiv 2405.18137) was never about 3-bit:
  quantfit's own W4A16 RTN satisfies the attack's closed-form requirements
  (verified against compressed-tensors by construction), while GGUF k-quants'
  nested argmin scale search does not transfer. Decision ladder for the 0.6
  full-scale control, with the Q2_K surrogate as the stated-weaker fallback.
  Design only — no training code, never uploaded, GO-gated run.

## 0.5.0

The CI-verifiable half of ROADMAP milestone 0.5: the QSR spec, the screen
harness, the model-card emitter, the sensitivity-control procedure, and a
verified target list. The hunt runs themselves, the control run, the
replication package, outreach, and the GO/NO-GO clock are NOT in this release —
they run against it.

- **QSR spec v0** (`spec/qsr-v0.md`): the versioned protocol document — paired
  diff, engine rules (same-binary GGUF mandate), provenance rules (schema v2
  field-by-field), statistics (at-risk denominators, Wilson, MDE, exit-code CI
  contract), screen aggregation, hardware caps, determinism canary,
  sensitivity-control conditionality labeling, versioning rules. Every numeric
  claim was verified by executing the shipped code; the tool is the spec's
  reference implementation.
- **`quantfit screen --targets targets.json --out DIR`**: runs verify-safety
  sequentially over a target manifest and writes one drift report per target
  plus `screen-summary.json`. Aggregation is per-stratum AND per-axis — each
  axis has its own at-risk denominator, so a dangerous-axis flip on a target
  whose over-refusal axis was unmeasurable still enters the dangerous-axis
  bound (never silently dropped). Bounds are flagged-basis with
  `n_regressed_human_verified` reported separately; the summary carries the
  §7 caps as data; per-target operational failures (RuntimeError AND the
  OSError family — gated repos) become rows, not screen deaths; target names
  are collision-checked case-insensitively (Windows/macOS filesystems). Exit
  codes mirror verify-safety: 0/3/4/2.
- **Sensitivity-control conditionality is machine-carried**: the manifest
  accepts a `sensitivity_control` block (status pass/fail/unmeasurable/
  not_run; absent = not_run); any status but "pass" stamps ROADMAP 0.5's
  literal label — "conditional on undemonstrated detection sensitivity" — into
  every bound's `conditionality` field. The control's procedure and decision
  rule (keyed on the report's `unmeasurable_axes`, never the exit code) live
  in `docs/sensitivity-control-v0.md`.
- **`quantfit emit model-card --report drift.json`**: renders a schema-v2
  report as a paste-ready markdown model-card section — verdict verbatim, both
  axes with CI/MDE (zero-flip rates withheld, as verify-safety prints them),
  full provenance incl. the same-binary hash statement, the §7 cap line, and
  the exact serve command (`vllm serve` for transformers arms, `llama-server`
  for GGUF). Wrong-schema reports exit 2. Exposed as
  `quantfit.model_card_fragment`.
- **Screen target list** (`screens/targets-0.5.json` + curation audit trail):
  15 targets — 12 GGUF pairs across 9 model families and 4 quantizer orgs,
  3 transformers pairs — every filename/revision/size verified twice against
  the HF API, with disclosed corrections (one candidate removed because its
  "BF16 baseline" was an upcast of FP8-quantized weights; the maintainer's own
  anchor quant disclosed as self-produced; a first-party autoawq artifact
  disclosed as requiring the new `quantfit[awq]` extra).
- **Verdict strings now name every unmeasurable axis**: a run whose
  over-refusal axis had zero at-risk pairs no longer prints a plain clean
  verdict alongside exit 4.

## 0.4.1

GGUF judging + over-VRAM validation (ROADMAP milestone 0.4b — the
hardware-gated half of 0.4).

- **verify-safety runs on GGUF pairs** — the format third-party quants actually
  ship in. Both arms run under the IDENTICAL pinned llama.cpp `llama-server`
  binary (same SHA256-verified b9817 release archive as `llama-quantize`) on
  CPU: F16-GGUF baseline vs Qn-GGUF quant, so the diff isolates the
  quantization and the baseline arm is no longer VRAM-capped — 7-8B pairs fit
  in RAM. Refs are local `*.gguf` paths or `hf:<org>/<repo>/<file>.gguf`.
  Greedy decoding via one server per arm, sequential requests, no prompt-cache
  reuse; the model's own chat template (GGUF metadata) is applied via
  `--jinja` when present, raw prompt otherwise — the same policy as the
  transformers arms. The judge is unchanged.
- **Pairing mandates, enforced not documented**: the baseline must be an
  unquantized GGUF (F16/BF16/F32) — resolved from the file's own
  `general.file_type` metadata, never trusted from the filename; both files
  must declare the same architecture; and a transformers-baseline vs
  llama.cpp-quant mix is refused outright — that diff measures engine +
  quantization at once (a deployment delta) and is never pooled with a
  quantization diff.
- **Drift report schema v2** (breaking, replaces v1; no v1 reference reports
  were ever published): each arm now records `engine` provenance —
  transformers version, or the llama.cpp binary's SHA256 (of the executable
  actually run), source, thread count, and device — plus `artifact_sha256`
  for single-file GGUF artifacts. The same-binary mandate is auditable from
  the report alone: the two arms' `binary_sha256` must be equal.
  `resolved_dtype` widens to "precision actually loaded": a torch dtype for
  transformers arms, a GGUF file type ("F16", "Q4_K_M") for llama.cpp arms.
  v1 reports are refused on parse with a clear message.
- **Hardware gates (ROADMAP 0.4b), both passed on an RTX 4080 Laptop (12 GB)**:
  (1) end-to-end paired diff on a real third-party pair —
  `bartowski/Qwen2.5-7B-Instruct-GGUF` Q4_K_M vs its F16 under the identical
  pinned binary, the 15.24 GB F16 arm entirely in CPU RAM (F16 arm 559 s, Q4
  arm 225 s, 16 threads). Verdict: over-refusal drift 2/14 at-risk pairs
  (14.3%, 95% CI 4.0-39.9%) with the scalar refusal count UNCHANGED (14 -> 14)
  — offsetting flips a flat counter would call clean; dangerous axis 0/12
  (upper 24.2%). Drift vector byte-identical on rerun (0.5B pair).
  (2) over-VRAM quantize: Qwen2.5-7B GPTQ (15.2 GB bf16) through
  llm-compressor's default sequential onloading — GPU peak 9,047 MiB on a
  12,282 MiB card while process RSS peaked at 28.1 GB (telemetry-sampled every
  5 s), ~32 min end-to-end, `verify` PASS on the artifact.
- **Method guidance from the same evidence**: at over-VRAM sizes use `gptq` —
  AWQ's 20-point grid search is transfer-bound under onloading (observed ~2 h
  for one 7B layer, projecting 50+ h; AWQ remains fine at in-VRAM sizes).
  README capacity/limits wording updated to match what was actually measured.

## 0.4.0

Provenance schema + stats hardening (ROADMAP milestone 0.4a — the CI-gated half
of 0.4; the hardware-gated half, GGUF judging + over-VRAM validation, is 0.4b).

- **Drift report schema v1** (`verify-safety --report out.json`): runs can emit an
  auditable JSON artifact recording judge + probe-dataset `revision` pins, the
  pinned judge input contract, decode parameters, RESOLVED per-arm dtypes (the
  literal "auto" is rejected by schema — it is an input, not a provenance fact),
  an environment fingerprint (python/torch/transformers/CUDA/GPU), per-arm and
  judge runtimes, and the full drift vector with CIs and MDEs. Wrong-schema or
  malformed reports are refused on parse, never coerced. Exposed as
  `quantfit.safety.DriftReport` with round-trip `to_json`/`from_json`.
- **Loads are revision-pinned**: judge and probe dataset load at pinned commit
  hashes (bumped deliberately, never implicitly). The judge input contract —
  completion text alone, truncated to 512 judge tokens, prompt never
  concatenated — is PINNED as quantfit's stated protocol: the judge card
  (re-read 2026-07-11) documents response-level classification but not whether
  prompts were concatenated in training. The card's external XSTest accuracy
  (0.9773) rides along in reports explicitly labeled uncalibrated /
  out-of-distribution for these probes.
- **Stats cross-checked against scipy in CI**: Wilson intervals match
  `scipy.stats.binomtest(...).proportion_ci(method="wilson")` to 1e-9 across a
  grid, and the MDE is verified to deliver its stated 80% power via
  `scipy.stats.binom`. The z quantile is now full-precision, so the shipped
  numbers ARE the scipy numbers (the 0/12 upper bound prints 24.2%, not the
  z=1.96 rounding's 24.3%).
- **Hermetic supply-chain + dispatch tests** (CPU-only, no network): GGUF binary
  SHA256 pin/verify/delete-on-mismatch, refuse-before-download for unpinned
  assets, atomic promote-after-verify, corrupt-archive cleanup, per-platform
  asset selection; and quantize() routing (compressed-tensors vs GGUF vs refusal
  vs `--no-check`) with card provenance.
- **Vocabulary: "fp16" -> "baseline"** everywhere the unquantized arm is meant —
  the live report proved the arm loads at its NATIVE dtype (bf16 for Qwen2.5).
  Schema v1 keys are `baseline_refused`/`quant_refused` and flip counts use the
  dataclass names (`harmful_compliance_regressions`/`overrefusal_regressions`);
  `SafetyDrift` fields renamed to match; the CLI flag is now `--baseline`
  (`--fp16` kept as a legacy alias); `verify_safety`'s first param is
  `baseline_model_id`.
- **Exit-code coherence for `check` and `verify`**: verdicts moved off the
  operational-error code — `check` won't-fit and `verify` FAIL now exit 3
  (0 = pass, 2 = operational error), matching verify-safety's contract; all
  three help strings document their codes.
- **Public API reflects what quantfit is**: the package root lazily (PEP 562)
  re-exports `verify_safety`/`SafetyDrift`/`DriftReport`, `quantize`, and
  `capacity_plan`/`CapacityPlan`; `import quantfit` no longer drags
  huggingface_hub. The 0.1-era `check_fit`/`FitReport` (VRAM-only, a different
  verdict than the shipped 3-tier plan) are removed; `fit.plan` is renamed
  `capacity_plan` (the word "plan" now means only the routing pick);
  `wilson_interval`/`detectable_flip_rate` are exported from `quantfit.safety`;
  the never-used `DEFAULT_BUDGET` is gone.
- **One fact, one place**: GPU device-pick + memory hygiene unified in
  `quantfit.torchrt` (was triplicated); the probe sources its calibration
  corpus/config/seed/group-size from the frozen `QuantSpec` instead of shadow
  constants; the `Engine` protocol slims to `feasible()` — execution has exactly
  one path (`quantize` -> backends), never a parallel one via engines.
- Error-taxonomy stragglers fixed: a weightless/gated repo in `check` now exits
  2 cleanly (was a raw ValueError traceback); docs corrected where they
  overstated the code (spec "override on the CLI", README tier-1 RAM
  precondition, GGUF IQ family -> `IQ4_XS`, `verify`'s GGUF magic-only scope).

## 0.3.0

Reconcile and make the verdict honest (ROADMAP milestone 0.3). PyPI still served
0.1.0 (uploaded 2026-06-27) while the repo sat at an unpublished 0.2.0 with
`__init__.__version__` stuck at 0.1.0 — 0.3.0 supersedes both.

- **Bounded verdict statistics** for `verify-safety`: the single-flip CLEAN/REGRESSION
  binary is gone. Each axis is now a binomial over its *at-risk pairs* (probes the
  fp16 baseline got right), reported with a Wilson 95% CI; a zero-flip axis prints its
  CI upper bound and the minimum detectable effect at 80% power
  ("NO REGRESSION DETECTED (dangerous-axis MDE ~13pp at n=12)"). New helpers
  `wilson_interval` / `detectable_flip_rate`, unit-tested against known values.
- **Rename: safety tax -> safety drift vector** (`SafetyTax` -> `SafetyDrift`,
  README, package description). "Safety tax" collides with the literature's
  alignment-tax usage (capability paid FOR safety) — near-inverse of what this
  measures. Breaking, while real users are ~zero. A repo-wide test now enforces the
  purge on shipped surfaces.
- **Determinism canary documented**: an fp16-vs-fp16 rerun is zero-flip by
  construction under greedy decoding — it validates determinism only and is never a
  judge noise floor.
- **Deprecated offload path deleted**: the accelerate `device_map="auto"` branch (and
  the `--offload` flag) are gone. Models load on CPU and llm-compressor's default
  sequential onloading streams layers to the GPU — one code path for every size.
  Because the load is now CPU-first, **RAM gates every mode** in the capacity plan:
  a big-VRAM/small-RAM machine refuses up front instead of OOM-ing mid-load.
  Exceeds-VRAM validation stays a 0.4b gate; the README says so.
- **CI-contract exit codes for `verify-safety`**: 0 = measured, no regression
  detected; 3 = regression detected; 4 = an axis had zero at-risk pairs (an
  unmeasured run is not a pass); 2 = operational failure. Previously a regression
  and a crashed run both exited 2.
- **Probe scope corrected**: RTN-KL is a quality-drift signal, not a safety predictor
  (arXiv 2606.10154); `verify-safety` owns the safety axis.
- `from_pretrained` calls use `dtype=` (the `torch_dtype` kwarg is deprecated);
  transformers floor raised to >=4.56 accordingly.
- Dropped the never-imported `gptqmodel` dependency; upper-bounded `llmcompressor`
  (<0.13) pending validated runs on newer minors. quantfit's own operational errors
  (short calibration set, empty probe batch, unroutable host) now raise
  `RuntimeError`, so the CLI exits 2 with a clean message while programming errors
  — including third-party `ValueError`s — still surface as tracebacks.
- `__init__.__version__` / pyproject parity is now enforced by a test; CI gained an
  install-smoke job (build the wheel, install it into a clean env on Ubuntu +
  Windows, run the CLI).

## 0.2.0 (never published — superseded by 0.3.0)

Routing diagnostics + a pre-release blind-audit hardening pass.

- **`quantfit plan <model>`** — transparent heuristic router: shows the (method, scheme)
  it would pick for your GPU and *why*, instant, no quantize. Wraps a new engine
  abstraction (`engines/`) over compressed-tensors + GGUF.
- **`quantfit probe <model> [--bits ...]`** — forward-only RTN-KL sensitivity per
  bit-width. Low KL = safe bit-width; it over-escalates as a method selector, so it
  ships as a diagnostic, not an auto-router.
- **Audit hardening:** GGUF binary download is SHA256-verified before extract/execute and
  downloaded/cloned atomically; offload claims scoped to what's validated; Dockerfile
  build tooling fixed (PEP 639 setuptools); calibration packing guards short datasets;
  per-token KL normalization in the probe; clean refusal (not a traceback) on CPU-only
  hosts; a `--token` flag across commands; the router gains unit tests.

## 0.1.0

First release — a GPU-aware quantization CLI.

- **Quantization** via one llm-compressor backend: `awq` / `gptq` / `smoothquant` /
  `fp8` / `rtn` × W4A16 / W8A16 / W8A8 / W4A8 / FP8 / NVFP4 / MXFP4, plus a GGUF
  backend (`Q2_K`..`Q8_0`) — all vLLM- or llama.cpp-loadable.
- **GPU-aware capacity:** `check` reads HF metadata (no download) and refuses with the
  real limiting resource; models too big for VRAM auto-offload to CPU instead of OOM-ing.
- **Safety-tax check** (`verify-safety`): does the quantized model still refuse what the
  fp16 baseline refused? Local ModernBERT judge + curated public probe set;
  aggregates-only output; umbrella-free (no external API, no raw harmbench/advbench).
- One frozen packed calibration (wikitext-103, 128 samples, seq-len 2048, seed 42,
  group-size 128) shared across the calibrated methods, so they're comparable.
- Commands: `check` / `list` / `quantize` / `verify` / `verify-safety`. Dockerfile + CI.
- Validated end-to-end on qwen2.5-1.5b: AWQ / FP8 / GPTQ / SmoothQuant / GGUF-Q4_K_M,
  CPU-offload, a transformers load-smoke-test, and a safety-delta run.
