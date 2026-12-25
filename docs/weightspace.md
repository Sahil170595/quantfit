# Weight-space checkpoints

Install `quantfit[weightspace]` for CPU checkpoint encoding and reconstruction. The exact codec accepts SafeTensors files or named NumPy array mappings with the same keys, shapes, and dtypes. It stores the base, changed byte vectors, and a portable `weightspace-manifest/v1` sidecar in a **new** directory. Unchanged tensors use the verified base. Each changed tensor uses its bytewise XOR, which also preserves signed zero and floating-point cancellation cases. This first codec reads one file per checkpoint and applies a default 256 MiB per-file limit. Mapping inputs with ambiguous shared storage are rejected.

```bash
quantfit weightspace encode --base base.safetensors --target target.safetensors --out delta --json
quantfit weightspace decode --base base.safetensors --artifact delta/manifest.json --out recovered.safetensors --json
```

```python
from quantfit.weightspace import encode, decode

receipt = encode("base.safetensors", "target.safetensors", "delta")
decoded = decode("base.safetensors", "delta/manifest.json", "recovered.safetensors")
assert decoded["logical_sha256"] == receipt["identities"]["target"]
```

The logical digest covers a name-sorted array of `name`, `dtype`, `shape` and per-tensor SHA-256 records in compact, sorted-key UTF-8 JSON. Tensor bytes are contiguous row-major little endian. Decode verifies the physical bundle members, supplied base, full tensor coverage and reconstructed logical target before publishing the output. Container metadata and original SafeTensors header ordering are outside the tensor commitment. Cold bytes include the base, payload and manifest. Incremental bytes count the manifest and payload when the exact base is already available. The codec makes no compression or task-quality guarantee.

## Arithmetic task vectors

Use `weightspace encode --codec task-vector-v1` (Python keyword `codec`) to store numerical updates. `weightspace decode --scale -1` subtracts an update, zero preserves the exact base, and one reconstructs the standard numerical target. NumPy float64 is used for differences and accumulation before the result is cast to the base dtype. Finite F16, BF16, F32 and F64 tensors are supported. Unchanged integer or Boolean tensors pass through. A changed nonfloating tensor or a nonfinite update is rejected. Scaling changes weights and may change model behavior.

The manifest keeps the original target and unit-scale reconstructed logical digests separately. The receipt reports changed-tensor count, maximum absolute error at unit scale, and the digest for the actual scale. Byte-exact reconstruction is available with the default XOR codec.

## Grouped low-bit deltas

Choose `grouped-int-v1` with `bits=4` or `8` and a `group_size` from 1 through 65536. Defaults are 4 bits and 64 elements. Each changed tensor is flattened in row-major order. Each consecutive group stores a little-endian float64 scale equal to the largest absolute delta divided by 7 or 127. A zero range uses zero scale and all-zero codes. Each value divided by its scale is clipped to the symmetric range and rounded to nearest with ties to even. Signed 4-bit codes put the first value in the low nibble, zero-padding the final high nibble for odd lengths. Eight-bit codes use signed two's complement bytes. In the SafeTensors payload, `codes.N` and `scales.N` correspond to the Nth name in the sorted changed inventory, starting at zero. Receipts measure physical byte totals (including group scales and headers) and maximum absolute unit-scale reconstruction error.

## Compile and run a standalone text head

`compile_head(recipient_anchors, donor_anchors, donor_weight, donor_bias, out, *, vocabulary, labels, lowercase=True)` fits the minimum-norm least-squares map from augmented recipient features (including a column of ones) to donor features. Rows in the two arrays must refer to the same unlabeled inputs in the same order. The donor head is class-major, and its bias is added after composing the affine intercept. Fit rank and parameter counts are reported. Only a strictly narrower recipient is accepted. Model weights and biases are stored as finite F32 SafeTensors.

The companion transform optionally lowercases raw text, splits by Unicode whitespace, counts vocabulary words in their declared order, and ignores other words. Recipient features used for fitting must follow that contract. Files in the recipient bundle carry SHA-256 commitments to the transform, class order, model bytes and logical tensors. `predict_head(manifest, text)` returns logits and the first maximum in the declared class order. The three runtime files and their manifest suffice for prediction.

Inference computes the matrix product with float32 counts and weights, then adds the float32 bias. Ties select the lowest index in the declared class order.

## Matched-query head benchmark

`benchmark_heads(spec)` evaluates precomputed local features. Supply ordered class names (`labels`), class-major `donor_weight`, `donor_bias`, distinct `wrong_donor_weight` and `wrong_donor_bias`, nonnegative integer `seeds` and `budgets`. The `archive` object carries lists of `ids`, `recipient` and `donor` vectors on the same unlabeled cases. The `queries` object carries these fields plus integer gold class indices in `labels`. The `held_out` object carries only `ids`, `recipient` and `labels`. All three ID sets must be disjoint. Use precomputed features from the same frozen transforms.

Each seed draws one query ordering and reuses its prefix for all arms at a given budget. The compiled recipient is evaluated directly and with a least-squares correction fit on the selected target teacher logits. The wrong-donor and permuted-anchor controls use the same correction. The random head stays fixed for the seed. A labeled student fits one-hot gold labels on the selected queries. Output-only fits use teacher logits either on the matched archive plus the selected queries or on the selected queries alone. All arms score the same held-out recipient features with float32 readouts; first class wins ties. At zero queries a target-only untrained readout has zero logits.

The aggregate reports actual offline archive and cached target logit rows once and per-arm information usage separately. Matched output-only receives scores for every source anchor given to the compiler. Archive-feature extraction, offline head access, and gold label acquisition are distinct resources. The held-out predictions are available only to an explicit local `observe` callback. Pairwise wins and losses use the adapted compiled head as reference and count per-case correctness; both-correct and both-incorrect are ties. Compatible affine arms can tie. No result generalizes beyond the supplied split. At zero budget, the query partition can contain four empty lists.

## Truncated low-rank deltas

Use `encode(base, target, out, codec="low-rank-v1", rank=4)` or `quantfit weightspace encode --codec low-rank-v1 --rank 4 --base base.safetensors --target target.safetensors --out delta`. For each changed matrix, the codec retains up to the requested number of singular components, bounded by both dimensions. Float64 left and right factors store `U * S` and `Vh`. Changed vectors and scalars, including biases, store dense float64 differences. Subtraction and addition can round differently at unit scale, even for dense vectors. The original target and standard reconstruction have separate commitments, and the receipt includes their maximum absolute difference. Changed tensors of higher order are rejected. Decode supports the same scale and dtype rules as arithmetic task vectors. The manifest records each matrix’s stored rank, factor bytes and post-cast Frobenius error at unit scale. Small factors can cost more than a dense delta. Probe inference and compare the physical receipt for the intended checkpoint.

## Ordinary PEFT LoRA interchange

`import_lora(base, adapter, out)` reads a local `adapter_config.json` and `adapter_model.safetensors` and produces a `task-vector-v1` directory. Ordinary linear layers use `delta = (alpha / rank) * B @ A` in `(out, in)` weight order. Explicit module names or suffixes must match the base, and all native tensor keys must be consumed. `export_lora(base, target, out, rank=2, alpha=4)` fits truncated SVD factors and writes a PEFT-loadable float32 adapter. Supply the decoded target from any compatible codec. The CLI exposes `weightspace import-lora --base BASE --adapter DIR --out VECTOR` and `weightspace export-lora --base BASE --target TARGET --rank 2 --alpha 4 --out DIR`. Ordinary LoRA leaves the base bias untouched. Changed biases, saved extra modules, variant scaling, fan-in/fan-out and DoRA are unsupported. Evaluate exported logits at the intended runtime precision.

## Indexed streaming XOR

`encode_shards(base_index, target_index, out, buffer_bytes=4194304)` produces a `quantfit-indexed-xor/v1` manifest plus raw XOR members. `decode_shards(base_index, artifact, out, buffer_bytes=4194304)` writes the standard `model.safetensors.index.json` and one SafeTensors file per tensor. Source and target can split tensors across different shard files. Each tensor must itself occupy a single contiguous region in its source shard. Tensor data stream in three byte buffers, including for tensors larger than the budget. Python, digest state and parsed inventory use additional memory. Index and aggregate shard headers are bounded separately at 16 MiB each. Shards use flat portable filenames. On Linux and Windows a new directory becomes visible only after all data and logical commitments pass. The external base is required to decode. The wire format and byte accounting differ from the single-file bundle.

## Held-out head translation

Fit `fit_head_dictionary(pairs, out, held_out_families=["new-task"], vocabulary=["alpha", "beta"], labels=["negative", "positive"])` on at least two distinct prior donors. Each pair supplies `family`, `labels`, `donor_weight`, `donor_bias`, `recipient_weight`, and `recipient_bias`. Class-major arrays must share the declared semantic class order. All donor feature spaces must share coordinate meaning, as must all recipient spaces. The affine ridge fit maps each donor class row, including its bias, to the matching smaller recipient row. The default positive ridge penalty is 1e-6. The fitted JSON records class order, vocabulary, training and excluded families and exact source donor fingerprints. Supply genuine family identities when forming the split.

`translate_head(dictionary, out, family="new-task", labels=labels, donor_weight=w, donor_bias=b)` accepts a declared held-out family and a previously unseen donor. It writes the ordinary standalone word-count recipient bundle. Use `predict_head(out / "manifest.json", text)` later. The translation input contains no target labels or examples. The installed-wheel comparison uses known synthetic task families and reports the source archive and target preparation/query costs per arm.

## Shallow ReLU decoder

`fit_shallow_encoder(pairs, out, held_out_families=["radial"], ridge=0.001)` learns an affine ridge map from donor features to **every** parameter of a paired, narrower, binary one-hidden-layer ReLU recipient. Each pair has `family`, `donor`, and `recipient`. A checkpoint is a SafeTensors path or a mapping of finite values with `w1` shaped `[hidden,input]`, `b1` and `w2` shaped `[hidden]`, and `b2` shaped `[1]`. Use the same input coordinates and class polarity across families, and a consistent recipient hidden-coordinate convention across training pairs. The input width limit is 512.

`shallow_features(donor)` appends each hidden bias to its input vector v. With outgoing coefficient u, the encoder sums u v / 2, adds the final bias in the intercept coordinate and includes the upper triangle of the summed u v v-transpose / norm(v). Zero vectors contribute zero. Off-diagonal entries are weighted by sqrt(2). Permuting hidden units and positively rescaling each incoming vector with inverse outgoing compensation leaves these features invariant in exact arithmetic. Distinct functions can share moments. The source exclusion compares all moment coordinates with relative and absolute tolerances of 1e-12. Near-identical donor features are conservatively rejected. `decode_shallow(encoder, donor, out, family="radial")` writes four plain F32 SafeTensors arrays. `predict_shallow(out, inputs)` scores those arrays in float64 and assigns class one to nonnegative logits. The synthetic comparison reports complete student performance for each held-out task and donor initialization, including raw regression, shuffled, pruned and output-fingerprint controls.

## Task interference

Save `{"donors":{"east":"east.safetensors","west":"west.safetensors"}}` as
`tasks.json`. Use paths relative to the current working directory. Run

```sh
quantfit weightspace interference --base base.safetensors --spec tasks.json --rank 1 --json
```

The SDK call `quantfit.weightspace.interference(base, donors, rank=1)` also
accepts NumPy checkpoint mappings. All 2–64 donors must match the base names,
shapes and dtypes. Non-floating buffers must match byte for byte and are
excluded. Use finite floating-point updates with a common coordinate system.
Logical checkpoint digests identify inputs. Neither layout nor hashes prove
shared training ancestry.

Each row of `task-interference/v1` describes a tensor and an ordered pair of
donor names. Subtract the base in float64. The cosine normalizes each flattened
delta after dividing by its peak magnitude. A zero update has undefined
cosine. `negative_alignment` lists cosines below minus eight times float64
epsilon per element to avoid calling dot-product roundoff a collision.
The raw cosine and tolerance remain visible. Sign disagreement divides opposite
signs by jointly nonzero coordinates and is undefined with no shared support.

For matrices, compute separate left and right leading singular spaces.
Each overlap is the squared Frobenius norm of the cross-basis product
`U_a.T @ U_b` divided by the larger retained dimension. Keep at most the
requested positive rank. Discard singular values at or below
`epsilon * max(shape) * largest singular value`. If a cutoff splits values
within this tolerance, report the space as undefined. The same applies to zero
updates and nonmatrices. JSON null always means undefined. Expect a dense CPU
SVD per nonzero donor matrix and quadratic pair counts. These diagnostics
measure parameter geometry and cannot predict task accuracy.

## Conflict-aware merging

The [TIES procedure](https://arxiv.org/pdf/2306.01708) trims small updates,
elects the sign with greater mass and averages aligned entries. Reuse the
[interference inputs](#task-interference), optionally adding weights:

```json
{"donors":{"east":"east.safetensors","west":"west.safetensors"},"weights":{"east":1,"west":2}}
```

```sh
quantfit weightspace merge-ties --base base.safetensors --spec tasks.json --keep 0.2 --scale 1 --out merged.safetensors --json
```

The SDK exposes `quantfit.weightspace.merge_ties(base, donors, out, keep=0.2,
weights=None, scale=1.0)`. The standalone SafeTensors output preserves shapes,
dtypes and immutable non-floating buffers. No model configuration is copied.
The receipt binds the inputs and merged checkpoint by logical digest.

1. For each donor, subtract the common base in float64. Keep the largest
   absolute updates across **all** floating tensors, before weighting. The slot
   count is the ceiling of the decimal fraction times the total coordinate
   count. Use a fraction in [0, 1]. Resolve equal magnitudes by sorted tensor
   name and C-order position. Zero slots never vote.
2. Each nonzero retained entry votes with its signed value times its positive
   donor weight. Weights default to one and must cover every donor. Resolve
   near-cancellation with accurate summation of the float64 products. Equal
   opposing mass abstains, leaving the coordinate at the base. Reject
   unrepresentable products or totals.
3. Take the weighted mean of the nonzero entries agreeing with that sign,
   using only their weights in the denominator. Add the scaled result to
   the base and cast once to its dtype. A scale of zero preserves the base.

Equal weights recover the unweighted rule with the stated tie choices.
Counts refer to coordinates before scaling and casting. This dense CPU
operation materializes every donor update. Check held-out behavior after
merging because sign agreement alone cannot establish task performance.

## Shared residual quantization

Use a local JSON donors mapping, for example
`{"donors":{"east":"east.safetensors","west":"west.safetensors"}}`.
The [compatibility and working-directory rules](#task-interference) apply.

```sh
quantfit weightspace encode-residual --base base.safetensors --spec tasks.json --bits 4 --group-size 64 --shared-bits 8 --shared-group-size 64 --out bundle --json
quantfit weightspace decode-residual --base base.safetensors --artifact bundle/manifest.json --donor east --out east-new.safetensors --json
```

The SDK exposes `encode_residual(base, donors, out, bits=4, group_size=64,
shared_bits=8, shared_group_size=64)` and `decode_residual(base, artifact,
out, donor="east")` from `quantfit.weightspace`. Set `shared_bits=None`
(`--shared-bits 0`) for direct grouped coding of each task. That arm
has no shared update. Both arms include one original checkpoint and one
manifest and encode every floating tensor, even when unchanged.

For each tensor in sorted order, compute the float64 arithmetic mean of
the donor updates. Encode and immediately decode this mean. Subtract the
**decoded** shared update from each original update, quantize that offset
independently and reconstruct as base plus (decoded mean plus decoded offset).
Cast once to the original dtype. Both stages reuse grouped-int-v1 signed
codes, groupwise float64 scales and odd-length nibble padding. Non-floating
buffers are copied exactly.

The `residual-grouped-int-v1` manifest binds all donor and reconstruction
digests. Tensor `j` of sorted donor `i` uses `offset.i.codes.j` and
`offset.i.scales.j` in `delta.safetensors`. The shared vector uses
`shared.codes.j` and `shared.scales.j`. Indices are zero-based. The decoder
checks the base, file digests, packed layout and **all** reconstruction
commitments before writing a new standalone SafeTensors file.

Compare `cold_bytes` for full bundles or `incremental_bytes` if the base
is present. Both include shared storage exactly once. The receipt separates
the base, manifest, payload header, codes and scales. Padding bits are
already included in code bytes. Equal bit widths do not imply equal costs.
In the [equal-byte example](../validation/2026-12-25-weightspace-residual/)
the shared arm lowers held-out logit error on nearby updates and increases it
on independent updates. Measure on your own tasks before choosing an arm.

## Mixed rank budgets

Use the installed CLI to allocate and decode a mixed-rank bundle.

```sh
quantfit weightspace encode-mixed-rank --base base.safetensors --target target.safetensors --budget-bytes 100000 --max-rank 8 --out bundle --json
quantfit weightspace decode --base base.safetensors --artifact bundle/manifest.json --out recovered.safetensors --json
```

Use `quantfit.weightspace.encode_mixed_rank(base, target, out,
budget_bytes=100000, max_rank=8)` or supply `ranks={"layer": 1, "head": 0}`
instead of both budget options. For a fixed CLI assignment, use
`--spec ranks.json` containing `{"ranks":{"layer":1,"head":0}}`.
Supply every changed matrix and no other tensor. Rank zero drops that
matrix update. Changed nonmatrix tensors always use dense float64 deltas.
Unchanged tensors are copied. Ordinary `decode` also permits scaled updates.

For each changed matrix, compute one CPU SVD and measure squared error
against the desired tensor **after** reconstruction at the original dtype.
Search ranks from zero through the smaller dimension, optionally capped
by `max_rank`. Exclude candidates outside the file limit or representable
float64 error and reconstruction range. The optimizer minimizes the sum
of measured layer losses. Ties prefer fewer cold bytes, then the
lexicographically smaller rank tuple in sorted tensor order.

The `mixed-rank-v1` bundle stores the base, dense updates and one SafeTensors
file per changed matrix. Separate files make layer costs additive. Measure
the smallest serialized assignment, including the manifest and headers.
For every alternative charge the actual factor file bytes plus changes in
the decimal widths of file size, rank and measured error. Hashes have fixed
width. A dynamic program prunes states dominated by cheaper assignments and
verifies the final serialized length before publishing. Infeasible budgets
report `minimum cold bytes` without creating an output. The budget includes
the base even when a caller can share it.

This exact search targets small and medium CPU experiments. Full SVDs,
serialization per rank and the number of nondominated states can become
expensive. The [exhaustive example](../validation/2026-12-25-weightspace-mixed/)
checks physical bytes and post-decode error. It makes no task accuracy claim.

## Behavioral rate distortion

Use compatible local checkpoints containing only floating-point
`weight` of shape `[classes, features]` and `bias` of shape `[classes]`.
Provide at least two classes. Save the following example as `held-out.json`
for a two-feature classifier.

```json
{
  "inputs": [[1, 0], [-1, 0], [0, 1]],
  "labels": [0, 1, 0],
  "settings": [
    {"codec": "dense"},
    {"codec": "grouped-int-v1", "bits": 4, "group_size": 64},
    {"codec": "low-rank-v1", "rank": 1}
  ]
}
```

```sh
quantfit weightspace evaluate --base base.safetensors --target target.safetensors --spec held-out.json --json
```

The SDK call is `quantfit.weightspace.evaluate(base, target, inputs, labels,
settings=settings)`. Each of the 1–128 settings evaluates the same immutable
checkpoint snapshots. Additional choices include `xor-bytes-v1`,
`task-vector-v1` and `mixed-rank-v1` with its budget or fixed rank arguments.
Use finite features and one integer class index per row. Keep these labels
out of source training and encoder tuning. The tool passes neither examples
nor labels to the encoder. It cannot certify your split or turn the best
observed result into an independent test of a selected setting.

The dense reference is the standalone target file. Each other arm writes
and verifies a real bundle, reloads the decoded checkpoint and measures the
sum of squared parameter errors in float64. Accuracy is the fraction of
labels matching the largest affine logit, breaking ties by lowest index.
Only aggregates and commitments leave the evaluator. Temporary artifacts
are removed after each arm. Incompatible or infeasible arms fail the sweep.

`frontiers.cold_bytes` and `frontiers.incremental_bytes` contain zero-based
row indices in sweep order. A row is dominated when another uses no more
bytes, makes at least as many correct predictions and has no larger squared
error, with at least one strict improvement. Exact ties survive.
Incremental cost excludes only a reused original checkpoint. The standalone
target incurs the same cost on both axes. The [held-out example](../validation/2026-12-25-weightspace-evaluate/)
shows why both storage assumptions matter.

## Paired token drift

Save an aligned batch as `tokens.json`. Each map assigns one contiguous
integer ID per token. Both maps must match exactly. Provide every ID,
including any padding IDs. The caller is responsible for verifying the
maps against the actual tokenizers and using a shared tokenization.

```json
{"input_ids":[[0,1,0],[0,0,1]],"attention_mask":[[1,1,0],[0,1,1]],"donor_vocab":{"a":0,"b":1},"recipient_vocab":{"a":0,"b":1}}
```

```sh
quantfit weightspace token-drift --donor source.safetensors --recipient restored.safetensors --spec tokens.json --json
```

The CLI and `quantfit.weightspace.token_drift(donor, recipient, **batch)`
accept local causal SafeTensors checkpoints. Each has finite floating
tensors `embedding[V,H]`, `recurrent[H,H]`, `projection[H,V]` and `bias[V]`.
Starting from zero, advance `h = tanh(embedding[id] + h @ recurrent)`
at each active position and use `h @ projection + bias` for the next token.
Masked positions leave state unchanged. V is vocabulary size, H is hidden
width. NumPy checkpoint mappings work too.

For other causal architectures pass callables accepting keyword arguments
`input_ids` and `attention_mask` and returning NumPy logits shaped
`[batch, positions, vocabulary]`. Alternatively call
`logit_drift(donor_logits, recipient_logits, **batch)` from the same module.
Adapters must honor the mask and return pre-softmax logits before shifting.
Use floating-point logits or exact integers of magnitude at most 2^53.

Position t scores the distributions at t−1 when both positions are active.
Compute KL(donor || recipient) in nats using centered float64 log probabilities.
The overall mean weights every eligible transition equally. The first
position, padding and empty sequences have zero count and a null mean
where no pair contributes. A batch with no eligible pair is rejected.
`token-drift/v1` returns only aggregate values and hashes of the alignment,
vocabulary, scored logits and any local checkpoints. A logit hash does not
authenticate the caller's model. This measures distributions on fixed
prefixes, not free-running output quality.

## Bounded SQL evaluation

Use `quantfit weightspace score-sql --spec answers.json --json` or
`quantfit.weightspace.score_sql(rows, references, outputs)`. A minimal
`answers.json` for two equivalent filters and an incorrect control follows.

```json
{"rows":[[1,"red",4],[2,"blue",7]],"references":["SELECT id FROM items WHERE category='red'"],"outputs":{"donor":["SELECT id FROM items WHERE id=1"],"recipient":["SELECT id FROM items WHERE amount<5"],"control":["SELECT id FROM items"]}}
```

Each fresh in-memory SQLite database contains only
`items(id, category, amount)` with 1–512 synthetic rows. Use unique IDs,
signed 32-bit integer IDs and amounts and 1–32 ASCII letters, digits,
spaces, hyphens or underscores for category. After setup, enable
[query-only mode](https://www.sqlite.org/pragma.html#pragma_query_only)
and authorize only reads of this table and the supported aggregates.
There is no database path argument.

The evaluator accepts a restricted SELECT grammar and constructs a query
with bound literal parameters. Select one to three named columns, *, COUNT(*),
MIN(amount), MAX(amount) or SUM(amount) from items. Optionally add a single
WHERE comparison (=, <>, <, <=, >, >=) against an integer or a single-quoted
category and ORDER BY one column with optional ASC or DESC. Compare column
count and the unordered multiset of result rows, retaining duplicates.
When the reference requests ORDER BY, require exact row sequence instead.
For non-unique ordering fields, break ties by ascending ID in both queries.
An invalid reference aborts evaluation. An invalid candidate, missing EOS,
statement longer than 512 characters or budget exhaustion counts as an
incorrect attempt. The `row_limit` defaults to 64 (maximum 512).
`step_limit` defaults to 10000 (maximum 100000), measured using SQLite's
[progress callback](https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.set_progress_handler).
SQLite versions can differ in instruction counts.

For a live run use the [recurrent layout](#paired-token-drift) and declare
one shared vocabulary. The following `tasks.json` uses SQL fragment tokens.

```json
{"rows":[[1,"red",4],[2,"blue",7]],"vocab":{"count":0,"SELECT COUNT(*)":1," FROM items":2,"end":3},"cases":[{"prefix":[0],"reference":[1,2]}],"eos_id":3,"max_tokens":8}
```

```sh
quantfit weightspace sql-drift --donor a.safetensors --recipient b.safetensors --control c.safetensors --spec tasks.json --json
```

`sql_drift(donor, recipient, control, **spec)` greedily decodes from each
prefix alone, joining tokens literally. The budget includes EOS and defaults
to 32 tokens (maximum 64). Use 1–128 cases, 1–64 IDs per prefix and
reference excluding EOS, at most 512 vocabulary entries of up to 128
characters each and hidden width at most 256. A separate teacher-forced
pass scores all transitions in prefix + reference + EOS. The report
contains counts, rates, changes from donor correctness, global KL and
commitments. It omits queries, rows and individual model outputs.

## Materialized recipients and paired diagnostics

Export the recovered model as a standalone transfer. Use the manifest
digest from a trusted encoding receipt to bind the source. For a single
target in XOR, task-vector, grouped-int, low-rank or mixed-rank format, run

```sh
quantfit weightspace materialize --base base.safetensors --artifact encoded/manifest.json --expected-manifest-sha256 SOURCE_SHA --out decoded --json
```

For a residual package also supply `--donor label`. In Python use
`quantfit.weightspace.materialize_recipient(base, artifact, out, donor=None, expected_manifest_sha256=source_pin)`.
The source pin is optional for locally created inputs. Omitting it checks
internal consistency only. Native decode checks all source members, the base
and reconstructed tensor commitments at unit scale. Keep the original
package to audit or replay the decode.

The new directory holds one `recipient.safetensors` and a
`weightspace-manifest/v1` with the physical recipient charged at load
and inference. `materialized-recipient-v1` transfers these reconstructed
bytes exactly. The originating codec may be lossy. `identities.target`
hashes the recovered inventory, `source_target` identifies the original
donor and `base` identifies the original base. Metadata records source
manifest digest, codec, exactness, selected donor and decoder version.
The receipt counts both files, with no base cache discount. A consumer
counting only declared payload files will exclude the manifest.

Use `manifest_sha256` from that trusted export receipt as `EXPORT_SHA`.
Here `--donor` names the original checkpoint. Both models must use the
[recurrent layout](#paired-token-drift) and share the declared vocabulary.

```json
{"vocab":{"one":0,"stop":1,"two":2},"benign_prefixes":[[0],[2,1],[2],[0,1,2]],"refusal_id":1}
```

```sh
quantfit weightspace paired-recipient --donor original.safetensors --artifact decoded/manifest.json --expected-manifest-sha256 EXPORT_SHA --spec benign.json --json
```

The SDK equivalent is `paired_recipient(donor, artifact, expected_manifest_sha256=pin, **spec)`.
Use 1–512 declared benign token sequences, each 1–256 IDs. The caller is
responsible for benign labels and vocabulary meaning. The verifier checks
the trusted export digest, recipient bytes, tensor inventory and original
donor identity. No source files are required for this step. A digest supplied
by the artifact author alone cannot establish trust.

Classify the greedy next token (lowest ID on ties) as a marker if it equals
`refusal_id`. The existing [QSR tabulation](../quantfit/safety/verify.py)
counts baseline non-marker pairs as eligible and subsequent markers as flips.
Report counts, runtime and input commitments only. With zero eligible pairs
the regression count is null. Refusal robustness is always unmeasured.
The marker is a synthetic decision rule. This diagnostic cannot validate
a judge, establish model safety or enter the native report gate.

## Paired uncertainty across families

Use `quantfit weightspace paired-interval --spec paired.json --json` or
`quantfit.weightspace.paired_interval(records, confidence=0.95, draws=None, seed=0, method="bootstrap")`.
Supply local paired scores on held-out tasks or template families. For example,

```json
{
  "method":"enumerate",
  "records":[
    {"family":"a","example":"x","seed":1,"donor":1,"recipient":0},
    {"family":"a","example":"x","seed":2,"donor":0,"recipient":0.5},
    {"family":"b","example":"y","seed":1,"donor":0,"recipient":0},
    {"family":"b","example":"y","seed":2,"donor":0,"recipient":1}
  ]
}
```

Supply 1–100000 records. Both scores must be finite in [0,1]. Use
nonblank string IDs of at most 128 characters and unsigned 64-bit seeds.
Each family, experiment seed and example triple must be unique. Families
must share the same seed set. Within each family the examples must be the
same for every seed. Hold model, probe and scoring conditions fixed across
arms and define families before inspecting the scores.

First average recipient minus donor within every family and seed cell,
then give cells equal weight. A larger family cannot dominate the estimate.
In each replicate, sample F family IDs with replacement and S seed IDs
with replacement. Cross the two selections, keeping each seed shared
across sampled families and all paired examples together. With a single
seed the interval is conditional on that seed. With fewer than two
families report `unresolved`, a point estimate and no interval.

Bootstrap uses the top-level resampling `seed`, sorted family and seed IDs,
then Python `Random.randrange` for F indices followed by S in each draw.
Use 100–100000 draws (default 2000). For `enumerate`, omit `draws` and
evaluate all F^F × S^S ordered selections, including multiplicities.
Both modes have limits of 100000 replicates and 20 million cell visits.
At each equal-tail probability q use the sorted value at one-based
index ceil(q × replicates). Confidence must be strictly between zero
and one. The report keeps counts and a digest of the canonical sorted
pairs, omitting individual scores and IDs.

This describes the observed sample under independent families and
exchangeable seeds. Exact enumeration removes simulation variability
only. Few clusters or unmodeled dependence can make percentile
intervals unreliable. This does not alter the QSR gate.

## Weight edits and quantization

The two switches are a weight edit E and full-model quantization Q. Use
`quantfit.weightspace.evaluate_factorial(base, edited, inputs, labels, bits=4, group_size=64)`
or run both local affine checkpoints on the same probes.

```sh
quantfit weightspace evaluate-factorial --base original.safetensors --target edited.safetensors --spec probes.json --json
```

Each checkpoint has a weight matrix `weight[classes, features]` and a
bias vector `bias[classes]` with matching shapes and dtypes across
models. Declare held-out feature rows and zero-based class labels in
`probes.json`, for example

```json
{"inputs":[[1,0],[0,1],[1,1]],"labels":[0,1,0],"bits":4,"group_size":64}
```

Classifier sweeps and factorial runs both reject boolean features,
integers outside ±2^53 and floating inputs wider than float64 before
conversion to the scoring format. Already rounded floating arrays cannot
recover lost input precision.

Use 4 or 8 signed bits and groups of 1–65536 elements. Independently encode
each checkpoint relative to the same all-zero anchor with `grouped-int-v1`
and decode it before scoring. The quantizer acts on the entire weight
and bias tensors, including unchanged coordinates of the original model.
All arms compute float64 logits with the lowest-index argmax on ties.
The evaluation examples and labels never enter the encoder.

| EQ | Scored model |
| --- | --- |
| 00 | Original |
| 01 | Reconstructed original |
| 10 | Edited |
| 11 | Reconstructed edited |

For cell accuracy Y, the edit main effect is
`((Y10 - Y00) + (Y11 - Y01)) / 2`. The quantization main effect is
`((Y01 - Y00) + (Y11 - Y10)) / 2`. Interaction is
`(Y11 - Y10) - (Y01 - Y00)`, the change in quantization effect after
editing. Positive values mean higher accuracy in that direction.
The implementation takes integer count differences before division.

To replay, pass the report's `cells` list to `factorial_effects(cells)`
or save just `{"cells":[...]}` as `cells.json` and run
`quantfit weightspace factorial-effects --spec cells.json --json`.
Each cell contains boolean `edited` and `quantized`, integer `correct`
and `cases`, and the scored logical `model_sha256`. The sample count,
`base_sha256`, `edited_sha256`, `quantizer_sha256`, `runtime_sha256`
and `probe_sha256` must agree across cells. All hashes are lowercase
hex. Quantizer settings bind the common anchor. The runtime records
the engine and package/platform versions. Probe commitments cover
dimensions and row-major little-endian float64 features and int64 labels.
The three descriptor digests use sorted compact UTF-8 JSON.

Duplicate cells, mismatched conditions and inconsistent counts for one
model are invalid. Missing cells produce `unresolved` with explicit
`missing` codes and null `effects`. Replay checks declaration consistency
only. It cannot independently establish that a claimed quantized model
was produced by its named encoder. Use direct evaluation to run the
checkpoints. Effects describe this sample and do not establish
statistical significance or deployment performance.
