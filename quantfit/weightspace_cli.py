"""Command surface for CPU weight-space operations. Numerical imports are lazy."""

from __future__ import annotations


def add_parser(commands):
    parser = commands.add_parser("weightspace", help="Encode and reconstruct local model weights.")
    sub = parser.add_subparsers(dest="weight_cmd", required=True)
    enc = sub.add_parser("encode", help="Create a new directory containing a portable checkpoint delta.")
    enc.add_argument("--base", required=True, help="Base SafeTensors checkpoint.")
    enc.add_argument("--target", required=True, help="Target SafeTensors checkpoint.")
    enc.add_argument("--out", required=True, help="New bundle directory.")
    enc.add_argument(
        "--codec", choices=["xor-bytes-v1", "task-vector-v1", "grouped-int-v1", "low-rank-v1"], default="xor-bytes-v1"
    )
    enc.add_argument("--bits", type=int, choices=[4, 8], help="Signed group code width (default 4).")
    enc.add_argument("--group-size", type=int, help="Elements per quantization group (default 64).")
    enc.add_argument("--rank", type=int, help="Maximum retained matrix rank for low-rank-v1.")
    effects = sub.add_parser("factorial-effects", help="Compare matched edit and quantization accuracy counts.")
    effects.add_argument("--spec", required=True)
    factorial = sub.add_parser(
        "evaluate-factorial", help="Run a crossed edit and quantization experiment on classifiers."
    )
    for flag in ("--base", "--target", "--spec"):
        factorial.add_argument(flag, required=True)
    interval = sub.add_parser("paired-interval", help="Estimate paired uncertainty across held-out families and seeds.")
    interval.add_argument("--spec", required=True)
    material = sub.add_parser("materialize", help="Export a verified standalone recipient checkpoint.")
    for flag in ("--base", "--artifact", "--out"):
        material.add_argument(flag, required=True)
    material.add_argument("--donor", help="Required donor label for residual packages.")
    material.add_argument("--expected-manifest-sha256", help="Trusted digest of the source manifest.")
    paired = sub.add_parser("paired-recipient", help="Measure paired refusal-marker drift on benign prefixes.")
    for flag in ("--donor", "--artifact", "--spec", "--expected-manifest-sha256"):
        paired.add_argument(flag, required=True)
    score = sub.add_parser("score-sql", help="Compare exact bounded SQL outputs on synthetic local items.")
    score.add_argument("--spec", required=True)
    sql = sub.add_parser("sql-drift", help="Run three local causal checkpoints on synthetic SQL tasks.")
    for flag in ("--donor", "--recipient", "--control", "--spec"):
        sql.add_argument(flag, required=True)
    drift = sub.add_parser("token-drift", help="Compare teacher-forced next-token distributions.")
    for flag in ("--donor", "--recipient", "--spec"):
        drift.add_argument(flag, required=True)
    sweep = sub.add_parser("evaluate", help="Measure held-out classifier accuracy and physical codec costs.")
    for flag in ("--base", "--target", "--spec"):
        sweep.add_argument(flag, required=True)
    mixed = sub.add_parser("encode-mixed-rank", help="Minimize squared error within a physical byte budget.")
    for flag in ("--base", "--target", "--out"):
        mixed.add_argument(flag, required=True)
    bound = mixed.add_mutually_exclusive_group(required=True)
    bound.add_argument("--budget-bytes", type=int, help="Maximum cold bundle bytes including the base.")
    bound.add_argument("--spec", help="JSON object with a fixed ranks mapping for changed matrices.")
    mixed.add_argument("--max-rank", type=int, help="Optional per-matrix search cap for a byte budget.")
    pairs = sub.add_parser("interference", help="Compare task vectors before merging checkpoints.")
    pairs.add_argument("--base", required=True)
    pairs.add_argument("--spec", required=True, help="JSON object with a donors mapping of labels to local paths.")
    pairs.add_argument("--rank", type=int, default=1)
    ties = sub.add_parser("merge-ties", help="Trim and merge compatible donor updates by signed mass.")
    ties.add_argument("--base", required=True)
    ties.add_argument("--spec", required=True, help="JSON donors mapping and optional weights.")
    ties.add_argument("--keep", type=float, default=0.2, help="Fraction retained per donor before voting.")
    ties.add_argument("--scale", type=float, default=1.0)
    ties.add_argument("--out", required=True, help="New standalone SafeTensors checkpoint.")
    res = sub.add_parser("encode-residual", help="Share a quantized task vector between local donor updates.")
    for flag in ("--base", "--spec", "--out"):
        res.add_argument(flag, required=True)
    res.add_argument("--bits", type=int, choices=[4, 8], default=4)
    res.add_argument("--group-size", type=int, default=64)
    res.add_argument(
        "--shared-bits", type=int, choices=[0, 4, 8], default=8, help="Choose 0 for a direct grouped control."
    )
    res.add_argument("--shared-group-size", type=int, default=64)
    restore = sub.add_parser("decode-residual", help="Verify and recover one donor from a shared bundle.")
    for flag in ("--base", "--artifact", "--donor", "--out"):
        restore.add_argument(flag, required=True)
    comp = sub.add_parser("compile-head", help="Fit and export a standalone smaller classifier.")
    comp.add_argument("--spec", required=True, help="Local JSON compiler input.")
    comp.add_argument("--out", required=True, help="New recipient bundle directory.")
    bench = sub.add_parser("benchmark-heads", help="Compare classifiers at matched offline query budgets.")
    bench.add_argument("--spec", required=True, help="Local benchmark partitions, seeds and budgets in JSON.")
    pred = sub.add_parser("predict-head", help="Verify a standalone recipient and score raw text.")
    pred.add_argument("--artifact", required=True, help="Recipient manifest.json path.")
    pred.add_argument("--input-text", required=True, help="Raw text to classify.")
    for name, second in (("encode-shards", "--target-index"), ("decode-shards", "--artifact")):
        sh = sub.add_parser(name, help="Stream indexed SafeTensors through a bounded XOR buffer.")
        sh.add_argument("--base-index", required=True)
        sh.add_argument(second, required=True)
        sh.add_argument("--out", required=True)
        sh.add_argument("--buffer-bytes", type=int, default=4194304)
    fit = sub.add_parser("fit-head-dictionary", help="Fit a translator on archived paired heads.")
    fit.add_argument("--spec", required=True)
    fit.add_argument("--out", required=True)
    trans = sub.add_parser("translate-head", help="Write a standalone head for a held-out family.")
    trans.add_argument("--dictionary", required=True)
    trans.add_argument("--spec", required=True)
    trans.add_argument("--out", required=True)
    shallow_fit = sub.add_parser("fit-shallow", help="Fit a complete shallow recipient decoder.")
    shallow_fit.add_argument("--spec", required=True)
    shallow_fit.add_argument("--out", required=True)
    shallow_decode = sub.add_parser("decode-shallow", help="Write a standalone shallow classifier.")
    for flag in ("--encoder", "--donor", "--family", "--out"):
        shallow_decode.add_argument(flag, required=True)
    shallow_predict = sub.add_parser("predict-shallow", help="Run a standalone shallow classifier on numerical inputs.")
    shallow_predict.add_argument("--checkpoint", required=True)
    shallow_predict.add_argument("--spec", required=True)
    imp = sub.add_parser("import-lora", help="Import an ordinary PEFT Linear adapter as a task vector.")
    imp.add_argument("--base", required=True)
    imp.add_argument("--adapter", required=True)
    imp.add_argument("--out", required=True)
    exp = sub.add_parser("export-lora", help="Factor a checkpoint update into an ordinary PEFT Linear adapter.")
    for flag in ("--base", "--target", "--out"):
        exp.add_argument(flag, required=True)
    exp.add_argument("--rank", type=int, required=True)
    exp.add_argument("--alpha", type=float)
    dec = sub.add_parser("decode", help="Verify a delta and recover a new SafeTensors checkpoint.")
    dec.add_argument("--base", required=True, help="Base SafeTensors checkpoint.")
    dec.add_argument("--artifact", required=True, help="Bundle manifest.json path.")
    dec.add_argument("--scale", type=float, default=1.0, help="Multiplier applied to a numerical update.")
    dec.add_argument("--out", required=True, help="New SafeTensors output file.")


def run(args, emit):
    from quantfit.weightspace import (
        benchmark_heads,
        compile_head,
        decode,
        decode_residual,
        decode_shallow,
        decode_shards,
        encode,
        encode_mixed_rank,
        encode_residual,
        encode_shards,
        evaluate,
        evaluate_factorial,
        export_lora,
        factorial_effects,
        fit_head_dictionary,
        fit_shallow_encoder,
        import_lora,
        interference,
        materialize_recipient,
        merge_ties,
        paired_interval,
        paired_recipient,
        predict_head,
        predict_shallow,
        score_sql,
        sql_drift,
        token_drift,
        translate_head,
    )
    from quantfit.weightspace.head import load_spec, require

    if args.weight_cmd == "encode":
        result = encode(
            args.base,
            args.target,
            args.out,
            codec=args.codec,
            bits=args.bits,
            group_size=args.group_size,
            rank=args.rank,
        )
    elif args.weight_cmd in ("factorial-effects", "evaluate-factorial"):
        spec = load_spec(args.spec)
        if args.weight_cmd == "factorial-effects":
            require(spec.keys() == {"cells"}, "expected factorial cells")
            result = factorial_effects(spec["cells"])
        else:
            require(
                {"inputs", "labels"} <= spec.keys() <= {"inputs", "labels", "bits", "group_size"},
                "invalid factorial evaluation spec",
            )
            result = evaluate_factorial(args.base, args.target, **spec)
        return emit(
            args,
            f"weightspace/{args.weight_cmd}",
            0,
            result,
            lambda: print(result["effects"] or f"Unresolved, missing {result['missing']}"),
        )
    elif args.weight_cmd == "paired-interval":
        spec = load_spec(args.spec)
        require(
            "records" in spec and spec.keys() <= {"records", "confidence", "draws", "seed", "method"},
            "invalid paired interval spec",
        )
        result = paired_interval(**spec)
        return emit(
            args,
            "weightspace/paired-interval",
            0,
            result,
            lambda: print(
                f"{result['families']} families, recipient minus donor {result['estimate']:.6g}, interval {result['interval'] or result['status']}"
            ),
        )
    elif args.weight_cmd == "materialize":
        result = materialize_recipient(
            args.base, args.artifact, args.out, donor=args.donor, expected_manifest_sha256=args.expected_manifest_sha256
        )
    elif args.weight_cmd == "paired-recipient":
        spec = load_spec(args.spec)
        require(spec.keys() == {"vocab", "benign_prefixes", "refusal_id"}, "invalid benign slice spec")
        result = paired_recipient(
            args.donor, args.artifact, expected_manifest_sha256=args.expected_manifest_sha256, **spec
        )
        return emit(
            args,
            "weightspace/paired-recipient",
            0,
            result,
            lambda: print(f"{result['overrefusal_at_risk']} eligible benign pairs, diagnostic only. Gate unavailable."),
        )
    elif args.weight_cmd in ("score-sql", "sql-drift"):
        spec = load_spec(args.spec)
        if args.weight_cmd == "score-sql":
            needed = {"rows", "references", "outputs"}
            require(needed <= spec.keys() <= needed | {"row_limit", "step_limit"}, "invalid SQL score spec")
            result = score_sql(**spec)
        else:
            needed = {"rows", "cases", "vocab", "eos_id"}
            require(
                needed <= spec.keys() <= needed | {"max_tokens", "row_limit", "step_limit"}, "invalid SQL task spec"
            )
            result = sql_drift(args.donor, args.recipient, args.control, **spec)
        return emit(args, f"weightspace/{args.weight_cmd}", 0, result, lambda: print(result["arms"]))
    elif args.weight_cmd == "token-drift":
        spec = load_spec(args.spec)
        require(
            spec.keys() == {"input_ids", "attention_mask", "donor_vocab", "recipient_vocab"}, "invalid token drift spec"
        )
        result = token_drift(args.donor, args.recipient, **spec)
        return emit(
            args,
            "weightspace/token-drift",
            0,
            result,
            lambda: print(f"{result['count']} pairs, mean KL {result['mean_kl_nats']:.6g} nats"),
        )
    elif args.weight_cmd == "evaluate":
        spec = load_spec(args.spec)
        require(spec.keys() == {"settings", "inputs", "labels"}, "expected settings, inputs and labels")
        result = evaluate(args.base, args.target, **spec)
        return emit(
            args,
            "weightspace/evaluate",
            0,
            result,
            lambda: print(
                f"{len(result['rows'])} arms, {result['cases']} cases, frontier indices {result['frontiers']}"
            ),
        )
    elif args.weight_cmd == "encode-mixed-rank":
        ranks = None
        if args.spec is not None:
            spec = load_spec(args.spec)
            require(spec.keys() == {"ranks"} and isinstance(spec["ranks"], dict), "expected ranks mapping")
            ranks = spec["ranks"]
        result = encode_mixed_rank(
            args.base, args.target, args.out, budget_bytes=args.budget_bytes, ranks=ranks, max_rank=args.max_rank
        )
    elif args.weight_cmd == "encode-residual":
        spec = load_spec(args.spec)
        require(spec.keys() == {"donors"}, "expected donors mapping")
        result = encode_residual(
            args.base,
            spec["donors"],
            args.out,
            bits=args.bits,
            group_size=args.group_size,
            shared_bits=args.shared_bits or None,
            shared_group_size=args.shared_group_size,
        )
    elif args.weight_cmd == "decode-residual":
        result = decode_residual(args.base, args.artifact, args.out, donor=args.donor)
    elif args.weight_cmd == "merge-ties":
        spec = load_spec(args.spec)
        require({"donors"} <= spec.keys() <= {"donors", "weights"}, "expected donors and optional weights")
        result = merge_ties(
            args.base, spec["donors"], args.out, keep=args.keep, scale=args.scale, weights=spec.get("weights")
        )
    elif args.weight_cmd == "interference":
        spec = load_spec(args.spec)
        require(spec.keys() == {"donors"}, "expected donors mapping")
        result = interference(args.base, spec["donors"], rank=args.rank)
        return emit(
            args,
            "weightspace/interference",
            0,
            result,
            lambda: print(
                f"{len(result['rows'])} comparisons, {len(result['negative_alignment'])} negative alignments"
            ),
        )
    elif args.weight_cmd == "encode-shards":
        result = encode_shards(args.base_index, args.target_index, args.out, buffer_bytes=args.buffer_bytes)
    elif args.weight_cmd == "decode-shards":
        result = decode_shards(args.base_index, args.artifact, args.out, buffer_bytes=args.buffer_bytes)
    elif args.weight_cmd == "fit-head-dictionary":
        spec = load_spec(args.spec)
        required = {"pairs", "held_out_families", "vocabulary", "labels"}
        require(required <= spec.keys() <= required | {"lowercase", "ridge"}, "incorrect dictionary fitting fields")
        result = fit_head_dictionary(out=args.out, **spec)
    elif args.weight_cmd == "translate-head":
        spec = load_spec(args.spec)
        require(spec.keys() == {"family", "donor_weight", "donor_bias", "labels"}, "incorrect translation fields")
        result = translate_head(args.dictionary, args.out, **spec)
    elif args.weight_cmd == "fit-shallow":
        spec = load_spec(args.spec)
        require(
            {"pairs", "held_out_families"} <= spec.keys() <= {"pairs", "held_out_families", "ridge"},
            "incorrect shallow fitting fields",
        )
        result = fit_shallow_encoder(out=args.out, **spec)
    elif args.weight_cmd == "decode-shallow":
        result = decode_shallow(args.encoder, args.donor, args.out, family=args.family)
    elif args.weight_cmd == "predict-shallow":
        spec = load_spec(args.spec)
        require(spec.keys() == {"inputs"}, "expected inputs field")
        result = predict_shallow(args.checkpoint, spec["inputs"])
        return emit(args, "weightspace/predict-shallow", 0, result, lambda: print(result["classes"]))
    elif args.weight_cmd == "import-lora":
        result = import_lora(args.base, args.adapter, args.out)
    elif args.weight_cmd == "export-lora":
        result = export_lora(args.base, args.target, args.out, rank=args.rank, alpha=args.alpha)
    elif args.weight_cmd == "benchmark-heads":
        result = benchmark_heads(load_spec(args.spec))
        return emit(
            args,
            "weightspace/benchmark-heads",
            0,
            result,
            lambda: print(f"{len(result['trials'])} trials, {result['held_out_cases']} held-out cases"),
        )
    elif args.weight_cmd == "compile-head":
        spec = load_spec(args.spec)
        required = {"recipient_anchors", "donor_anchors", "donor_weight", "donor_bias", "vocabulary", "labels"}
        require(required <= spec.keys() <= required | {"lowercase"}, "incorrect compiler input fields")
        result = compile_head(out=args.out, **spec)
    elif args.weight_cmd == "predict-head":
        result = predict_head(args.artifact, args.input_text)
    else:
        result = decode(args.base, args.artifact, args.out, scale=args.scale)
    return emit(
        args,
        f"weightspace/{args.weight_cmd}",
        0,
        result,
        lambda: print(
            result["label"]
            if args.weight_cmd == "predict-head"
            else f"{args.weight_cmd}: {result['codec']} -> {args.out}"
        ),
    )
