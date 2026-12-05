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
        decode_shards,
        encode,
        encode_shards,
        export_lora,
        fit_head_dictionary,
        import_lora,
        predict_head,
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
