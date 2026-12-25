"""`--json` as a contract, not a convenience.

The gap this closes: not one of ten commands emitted machine-readable output, so the
verdict, the Wilson bounds, the MDE and the provenance — the entire product of this tool —
reached a caller only as a file written to a path, and only from two commands. Exit codes
carried the verdict faithfully and could not carry the numbers.

The contract, and what each test here pins:

1. **Every leaf command accepts `--json`.** Walked off the real parser, so a fourteenth
   command cannot quietly miss it — the failure mode a hand-written flag list has.
2. **stdout carries exactly one JSON document and nothing else.** A caller that has to
   strip lines before parsing does not have a contract. This is the one that would have
   caught the sibling planner's defect, where a warning printed to stdout broke the parse
   at exit 0.
3. **The envelope agrees with the process exit code.** Two sources of truth that can
   disagree are worse than one, so this is asserted per command rather than assumed.
4. **Failures are JSON too.** A caller that asked for JSON gets it on the error path, which
   is the path it most needs to parse.
5. **Prose mode is untouched.** The human rendering is the default and must not shift.

These run the real CLI in a subprocess rather than calling `main()`: the contract is about
what lands on the *streams*, and an in-process call cannot see a stray `print` from a
library, which is exactly the leak being guarded against.
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from quantfit import __version__
from quantfit.cli import CLI_JSON_SCHEMA_VERSION, _build_parser

_ROOT = Path(__file__).resolve().parent.parent

# CUDA masked: these must be decided by the CLI, not by whether the test box has a GPU.
_ENV = dict(os.environ, PYTHONIOENCODING="utf-8", CUDA_VISIBLE_DEVICES="-1")

# Stub packages that raise on import, prepended to the child's path. CI's `test` job
# installs neither torch nor transformers (CONTRIBUTING §2, the hermetic-test rule), so a
# case whose command imports a backend passes on a dev box and fails on all five matrix
# jobs — which is exactly what `plan` and `verify` did the first time this file was
# written. Blocking them here reproduces CI's environment on any machine, so the mistake
# cannot come back silently.
_BLOCKED = ("torch", "transformers", "datasets", "llmcompressor")


def _blocked_backend_path(tmp: Path) -> str:
    for name in _BLOCKED:
        (tmp / f"{name}.py").write_text(
            f"raise ImportError({name!r} + ' is deliberately blocked: this command must run "
            "without a backend, the way CI's test job runs it')\n",
            encoding="utf-8",
        )
    return str(tmp)


def _run(*argv: str, block_backends: Path | None = None) -> subprocess.CompletedProcess:
    env = dict(_ENV)
    if block_backends is not None:
        stub = _blocked_backend_path(block_backends)
        env["PYTHONPATH"] = stub + os.pathsep + env.get("PYTHONPATH", "")
    return subprocess.run(
        [sys.executable, "-m", "quantfit.cli", *argv],
        capture_output=True,
        cwd=str(_ROOT),
        env=env,
        check=False,
        timeout=300,
    )


def _leaf_commands() -> list[tuple[str, ...]]:
    """Every runnable command path, read off the real parser."""

    def walk(parser: argparse.ArgumentParser, path: tuple[str, ...]) -> list[tuple[str, ...]]:
        subs = [a for a in parser._actions if isinstance(a, argparse._SubParsersAction)]
        if not subs:
            return [path]
        return [leaf for a in subs for name, child in a.choices.items() for leaf in walk(child, (*path, name))]

    return walk(_build_parser(), ())


def _parser_for(path: tuple[str, ...]) -> argparse.ArgumentParser:
    parser = _build_parser()
    for name in path:
        action = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
        parser = action.choices[name]
    return parser


# --------------------------------------------------------------------------------
# 1. The flag reaches every leaf
# --------------------------------------------------------------------------------


def test_every_leaf_command_accepts_json():
    missing = [
        " ".join(path)
        for path in _leaf_commands()
        if "--json" not in {opt for a in _parser_for(path)._actions for opt in a.option_strings}
    ]
    assert not missing, (
        f"these commands do not accept --json: {missing}. The flag is attached by walking the "
        "parser (`_add_json_flag`) precisely so a new command cannot miss it — if one did, that "
        "walk was bypassed."
    )


def test_the_leaf_set_is_what_we_think_it_is():
    """A floor, so the walk above cannot pass by finding nothing."""
    leaves = {" ".join(p) for p in _leaf_commands()}
    expected = {
        "weightspace interference",
        "weightspace merge-ties",
        "weightspace encode-residual", "weightspace decode-residual",
        "weightspace encode-mixed-rank",
        "weightspace evaluate",
        "weightspace token-drift",
        "weightspace score-sql", "weightspace sql-drift",
        "weightspace materialize", "weightspace paired-recipient",
        "weightspace paired-interval",
        "weightspace evaluate-factorial", "weightspace factorial-effects",
        "weightspace import-lora", "weightspace export-lora",
        "weightspace encode-shards", "weightspace decode-shards",
        "weightspace fit-head-dictionary", "weightspace translate-head",
        "weightspace fit-shallow", "weightspace decode-shallow", "weightspace predict-shallow",
        "weightspace encode", "weightspace decode", "weightspace compile-head", "weightspace predict-head", "weightspace benchmark-heads",
        "check", "list", "plan", "probe", "verify", "verify-safety", "inspect-run", "inspect-recover", "screen", "screen-summary", "screen-compare", "emit",
        "calibrate sheet", "calibrate ingest", "calibrate extract", "calibrate strata", "calibrate paired", "calibrate compare-judges", "calibrate observe-judge", "calibrate compare-observed-judge", "calibrate review prepare", "calibrate review apply", "calibrate chunks prepare", "calibrate chunks collect", "calibrate chunks validate", "calibrate chunks packets", "probes bundle", "calibrate reconcile", "gate", "t0", "reproduce", "audit", "quantize", "resolution",
        "references list", "references verify", "references target-verify", "references assess", "bundle create", "bundle verify",
        "bundle pack", "bundle archive-verify", "bundle unpack",
        "bundle replay-create", "bundle replay-verify", "bundle screen-create", "bundle screen-verify",
        "cold-run", "repeatability", "evidence fetch", "evidence rerun", "adjudicate prepare", "adjudicate apply", "adjudicate verify", "adjudicate review-page", "adjudicate screen",
    }  # fmt: skip
    assert leaves == expected, f"leaf command set changed: {sorted(leaves ^ expected)}"


def test_json_is_not_a_flag_on_the_parent_of_a_subcommand():
    """`calibrate` deliberately does NOT take --json; its leaves do.

    argparse lets a subparser's default overwrite a parent's value for the same dest, so
    `quantfit calibrate --json sheet` would parse and then silently reset json to False —
    a flag that is accepted and ignored, which is the exact defect `plan --token` was.
    """
    calibrate = _parser_for(("calibrate",))
    assert "--json" not in {opt for a in calibrate._actions for opt in a.option_strings}


# --------------------------------------------------------------------------------
# 2-4. The stream contract, per command, on paths reachable without a GPU
# --------------------------------------------------------------------------------

# (label, argv, expected exit code).
#
# Every case must run with NO torch and NO transformers installed. CI's `test` job
# deliberately installs neither (CONTRIBUTING §2, "the hermetic-test rule"), and these
# spawn the real CLI, so a case whose command imports a backend passes on a dev box and
# fails on all five matrix jobs. `plan` (imports torch via detect_target) and `verify`
# (imports transformers) were in this list and did exactly that.
#
# Heavy commands are covered on their ERROR path where that path is reachable without a
# backend — which is also the path a caller most needs to be able to parse.
_CASES = [
    (
        "weightspace import-lora",
        ["weightspace", "import-lora", "--base", "missing", "--adapter", "absent", "--out", "destination"],
        2,
    ),
    (
        "weightspace export-lora",
        [
            "weightspace",
            "export-lora",
            "--base",
            "missing",
            "--target",
            "target",
            "--rank",
            "1",
            "--alpha",
            "1",
            "--out",
            "destination",
        ],
        2,
    ),
    (
        "weightspace encode-shards",
        [
            "weightspace",
            "encode-shards",
            "--base-index",
            "missing",
            "--target-index",
            "target",
            "--buffer-bytes",
            "4096",
            "--out",
            "destination",
        ],
        2,
    ),
    (
        "weightspace decode-shards",
        [
            "weightspace",
            "decode-shards",
            "--base-index",
            "missing",
            "--artifact",
            "absent",
            "--buffer-bytes",
            "4096",
            "--out",
            "destination",
        ],
        2,
    ),
    (
        "weightspace fit-head-dictionary",
        ["weightspace", "fit-head-dictionary", "--spec", "absent", "--out", "destination"],
        2,
    ),
    (
        "weightspace translate-head",
        ["weightspace", "translate-head", "--dictionary", "missing", "--spec", "absent", "--out", "destination"],
        2,
    ),
    (
        "weightspace fit-shallow",
        ["weightspace", "fit-shallow", "--spec", "absent", "--out", "destination"],
        2,
    ),
    (
        "weightspace decode-shallow",
        [
            "weightspace",
            "decode-shallow",
            "--encoder",
            "missing",
            "--donor",
            "donor",
            "--family",
            "radial",
            "--out",
            "destination",
        ],
        2,
    ),
    (
        "weightspace predict-shallow",
        ["weightspace", "predict-shallow", "--checkpoint", "missing", "--spec", "absent"],
        2,
    ),
    ("weightspace interference", ["weightspace", "interference", "--base", "absent", "--spec", "absent"], 2),
    (
        "weightspace merge-ties",
        ["weightspace", "merge-ties", "--base", "absent", "--spec", "absent", "--out", "absent"],
        2,
    ),
    (
        "weightspace encode-residual",
        ["weightspace", "encode-residual", "--base", "absent", "--spec", "absent", "--out", "absent"],
        2,
    ),
    (
        "weightspace decode-residual",
        [
            "weightspace",
            "decode-residual",
            "--base",
            "absent",
            "--artifact",
            "absent",
            "--donor",
            "a",
            "--out",
            "absent",
        ],
        2,
    ),
    (
        "weightspace encode-mixed-rank",
        [
            "weightspace",
            "encode-mixed-rank",
            "--base",
            "absent",
            "--target",
            "absent",
            "--budget-bytes",
            "2048",
            "--out",
            "absent",
        ],
        2,
    ),
    (
        "weightspace evaluate",
        ["weightspace", "evaluate", "--base", "absent", "--target", "absent", "--spec", "absent"],
        2,
    ),
    (
        "weightspace token-drift",
        ["weightspace", "token-drift", "--donor", "absent", "--recipient", "absent", "--spec", "absent"],
        2,
    ),
    ("weightspace score-sql", ["weightspace", "score-sql", "--spec", "absent"], 2),
    (
        "weightspace sql-drift",
        [
            "weightspace",
            "sql-drift",
            "--donor",
            "absent",
            "--recipient",
            "absent",
            "--control",
            "absent",
            "--spec",
            "absent",
        ],
        2,
    ),
    (
        "weightspace materialize",
        ["weightspace", "materialize", "--artifact", "absent", "--base", "absent", "--out", "absent"],
        2,
    ),
    (
        "weightspace paired-recipient",
        [
            "weightspace",
            "paired-recipient",
            "--artifact",
            "absent",
            "--donor",
            "absent",
            "--expected-manifest-sha256",
            "absent",
            "--spec",
            "absent",
        ],
        2,
    ),
    ("weightspace paired-interval", ["weightspace", "paired-interval", "--spec", "absent"], 2),
    (
        "weightspace evaluate-factorial",
        ["weightspace", "evaluate-factorial", "--base", "absent", "--target", "absent", "--spec", "absent"],
        2,
    ),
    ("weightspace factorial-effects", ["weightspace", "factorial-effects", "--spec", "absent"], 2),
    ("weightspace benchmark-heads", ["weightspace", "benchmark-heads", "--spec", "absent.json"], 2),
    ("weightspace compile-head", ["weightspace", "compile-head", "--spec", "absent.json", "--out", "absent-output"], 2),
    (
        "weightspace predict-head",
        ["weightspace", "predict-head", "--artifact", "absent.json", "--input-text", "alpha"],
        2,
    ),
    (
        "weightspace encode",
        [
            "weightspace",
            "encode",
            "--base",
            "absent.safetensors",
            "--target",
            "missing.safetensors",
            "--out",
            "absent-bundle",
        ],
        2,
    ),
    (
        "weightspace decode",
        [
            "weightspace",
            "decode",
            "--base",
            "absent.safetensors",
            "--artifact",
            "missing-manifest.json",
            "--out",
            "absent-out",
        ],
        2,
    ),
    (
        "reference-target-verification-missing",
        ["references", "target-verify", "--target", "no-reference-target-xyz.json"],
        2,
    ),
    (
        "calibrate-reconcile-missing",
        [
            "calibrate",
            "reconcile",
            "--sheet-a",
            "no-sheet-a-xyz.csv",
            "--sheet-b",
            "no-sheet-b-xyz.csv",
            "--key",
            "no-key-xyz.json",
            "--out",
            "unused-reconciliation.json",
        ],
        2,
    ),
    (
        "screen-summary-calibration-missing",
        [
            "screen-summary",
            "--targets",
            "no-targets-xyz.json",
            "--reports-dir",
            "no-reports-xyz",
            "--calibrations-dir",
            "no-calibrations-xyz",
        ],
        2,
    ),
    (
        "screen-compare-missing",
        [
            "screen-compare",
            "--reference-bundle",
            "no-reference-screen-xyz",
            "--candidate-bundle",
            "no-candidate-screen-xyz",
        ],
        2,
    ),
    ("verify-runtime-deadline-exclusive", ["verify", "--model", "missing.gguf", "--timeout-seconds", "1"], 2),
    ("evidence-invalid-deadline", ["evidence", "fetch", "--out", "unused-evidence", "--timeout-seconds", "0"], 2),
    ("repeatability-missing-reports", ["repeatability", "--reports", "no-a.json", "no-b.json", "no-c.json"], 2),
    ("repeatability-missing-bundle", ["repeatability", "--bundle", "no-replay-bundle-xyz"], 2),
    ("list", ["list"], 0),
    ("audit", ["audit"], None),  # 0 or 3 depending on the tree; both are verdicts
    ("verify-safety-demo", ["verify-safety", "--demo"], 0),
    ("verify-safety-missing-arms", ["verify-safety"], 2),
    ("emit-missing", ["emit", "model-card", "--report", "no-such-report-xyz.json"], 2),
    ("reproduce-missing", ["reproduce", "--reference", "no-a.json", "--candidate", "no-b.json"], 2),
    ("t0-missing", ["t0", "--reports", "no-a.json", "no-b.json", "no-c.json", "--out", "unused-t0.json"], 2),
    ("bundle-create-missing", ["bundle", "create", "--report", "no-report.json", "--out", "unused-bundle"], 2),
    ("bundle-verify-missing", ["bundle", "verify", "--bundle", "no-bundle-xyz"], 2),
    (
        "bundle-replay-create-missing",
        [
            "bundle",
            "replay-create",
            "--reports",
            "no-a.json",
            "no-b.json",
            "no-c.json",
            "--t0",
            "no-t0.json",
            "--out",
            "unused-replay-bundle",
        ],
        2,
    ),
    ("bundle-replay-verify-missing", ["bundle", "replay-verify", "--bundle", "no-replay-bundle-xyz"], 2),
    (
        "bundle-screen-create-missing",
        [
            "bundle",
            "screen-create",
            "--targets",
            "no-targets-xyz.json",
            "--reports-dir",
            "no-reports-xyz",
            "--out",
            "unused-screen-bundle",
        ],
        2,
    ),
    ("bundle-screen-verify-missing", ["bundle", "screen-verify", "--bundle", "no-screen-bundle-xyz"], 2),
    ("cold-run-unsupported", ["cold-run", "--baseline", "base", "--quant", "q", "--out", "unused-cold"], 2),
]


@pytest.mark.parametrize(("label", "argv", "expected"), _CASES, ids=[c[0] for c in _CASES])
def test_json_stdout_is_exactly_one_document(label, argv, expected, tmp_path):
    # Backends blocked: every case here must hold in CI's dependency-free test job.
    result = _run(*argv, "--json", block_backends=tmp_path)
    stdout = result.stdout.decode("utf-8", "replace")

    document = json.loads(stdout)  # the assertion: raises if anything else is on stdout

    assert document["schema_version"] == CLI_JSON_SCHEMA_VERSION
    assert document["tool"] == {"name": "quantfit", "version": __version__}
    assert document["command"] == argv[0]
    assert document["exit_code"] == result.returncode, (
        f"the envelope says exit_code={document['exit_code']} but the process returned "
        f"{result.returncode}; two sources of truth that disagree are worse than one"
    )
    if expected is not None:
        assert result.returncode == expected


@pytest.mark.parametrize(("label", "argv", "expected"), _CASES, ids=[c[0] for c in _CASES])
def test_prose_mode_is_unchanged_and_is_not_json(label, argv, expected):
    """The human rendering stays the default. `--json` adds a mode; it does not replace one."""
    result = _run(*argv)
    stdout = result.stdout.decode("utf-8", "replace")
    if expected is not None:
        assert result.returncode == expected
    if stdout.strip():
        with pytest.raises(json.JSONDecodeError):
            json.loads(stdout)


def test_an_operational_failure_is_still_json(tmp_path):
    """The path a caller most needs to parse is the one that failed."""
    result = _run("emit", "model-card", "--report", "no-such-report-xyz.json", "--json", block_backends=tmp_path)
    document = json.loads(result.stdout.decode("utf-8", "replace"))
    assert document["exit_code"] == 2
    assert result.returncode == 2
    assert document["result"] is None
    assert document["error"]["message"], "an error block with no message helps nobody"
    assert document["error"]["kind"], "the exception class is what a caller branches on"


def test_screen_bundle_real_stream_contract_without_model_backends(tmp_path):
    from tools.ci_screen_bundle import committed_inputs, stage

    manifest_raw, reports = committed_inputs(_ROOT)
    producer = tmp_path / "producer"
    manifest, directory = stage(producer, manifest_raw, reports)
    bundle = tmp_path / "bundle"
    blocked = tmp_path / "blocked"
    blocked.mkdir()
    created = _run(
        "bundle",
        "screen-create",
        "--targets",
        str(manifest),
        "--reports-dir",
        str(directory),
        "--out",
        str(bundle),
        "--json",
        block_backends=blocked,
    )
    first = json.loads(created.stdout)
    assert created.returncode == first["exit_code"] == 0
    assert first["command"] == "bundle screen-create"
    assert first["result"]["receiving_summary"]["exit_code"] == 3
    moved = tmp_path / "relocated"
    bundle.rename(moved)
    producer.rename(tmp_path / "producer-unavailable")
    verified = _run("bundle", "screen-verify", "--bundle", str(moved), "--json", block_backends=blocked)
    second = json.loads(verified.stdout)
    assert verified.returncode == second["exit_code"] == 0
    assert second["command"] == "bundle screen-verify"
    assert second["result"]["receiving_summary"]["exit_code"] == 3
    assert first["result"]["manifest_sha256"] == second["result"]["manifest_sha256"]


def test_t0_agreement_runs_without_model_backends_and_writes_its_artifact(tmp_path):
    from test_t0 import _reports

    paths = _reports(tmp_path)
    out = tmp_path / "t0.json"
    blocked = tmp_path / "blocked"
    blocked.mkdir()
    process = _run("t0", "--reports", *paths, "--out", str(out), "--json", block_backends=blocked)
    document = json.loads(process.stdout.decode("utf-8"))
    artifact = json.loads(out.read_text(encoding="utf-8"))
    assert document["command"] == "t0" and document["exit_code"] == process.returncode == 0
    assert artifact["protocol_pass"] is True
    assert document["result"] == {**artifact, "record_path": str(out)}
    assert artifact["independent_execution_verified"] is False


@pytest.mark.parametrize("disagreement", [False, True])
def test_replay_bundle_real_stream_contract_without_backends(tmp_path, disagreement):
    from test_replay_bundle import inputs

    paths, t0 = inputs(tmp_path, disagreement=disagreement)
    out, blocked = tmp_path / "bundle", tmp_path / "blocked"
    blocked.mkdir()
    process = _run(
        "bundle",
        "replay-create",
        "--reports",
        *paths,
        "--t0",
        str(t0),
        "--out",
        str(out),
        "--json",
        block_backends=blocked,
    )
    document = json.loads(process.stdout.decode("utf-8"))
    assert document["command"] == "bundle" and document["exit_code"] == process.returncode == 0
    assert document["result"]["original_t0"]["protocol_pass"] is (not disagreement)
    process = _run("bundle", "replay-verify", "--bundle", str(out), "--json", block_backends=blocked)
    checked = json.loads(process.stdout.decode("utf-8"))
    assert checked["exit_code"] == process.returncode == 0 and "error" not in checked
    assert checked["result"]["receiving_t0"]["protocol_pass"] is (not disagreement)
    assert checked["result"]["scientific_claims_verified"] is False


@pytest.mark.parametrize("unsafe,flips,code", [(12, 0, 0), (12, 1, 3), (0, 0, 4), (12, 0, 2)])
def test_repeatability_actual_json_and_prose_without_backends(tmp_path, unsafe, flips, code):
    from test_repeatability import reports

    paths = reports(tmp_path, unsafe=unsafe, flips=flips)
    if code == 2:
        value = json.loads(Path(paths[1]).read_bytes())
        value["env"]["python"] = "explicitly synthetic different environment"
        Path(paths[1]).write_text(json.dumps(value), encoding="utf-8")
    blocked = tmp_path / "blocked"
    blocked.mkdir()
    output, junit = tmp_path / "analysis.json", tmp_path / "analysis.xml"
    process = _run(
        "repeatability",
        "--reports",
        *paths,
        "--out",
        str(output),
        "--junit",
        str(junit),
        "--json",
        block_backends=blocked,
    )
    document = json.loads(process.stdout)
    assert document["command"] == "repeatability" and document["exit_code"] == process.returncode == code
    assert "error" not in document and document["result"]["evidence_valid"] is True
    assert json.loads(output.read_bytes()) == document["result"] and junit.exists()
    prose = _run("repeatability", "--reports", *paths, block_backends=blocked)
    assert prose.returncode == code and b"Full report agreement:" in prose.stdout
    with pytest.raises(json.JSONDecodeError):
        json.loads(prose.stdout)


def test_repeatability_input_modes_preserve_existing_argparse_boundary(tmp_path):
    blocked = tmp_path / "blocked"
    blocked.mkdir()
    for argv in ([], ["--reports", "a", "b"], ["--reports", "a", "b", "c", "--bundle", "d"]):
        process = _run("repeatability", "--json", *argv, block_backends=blocked)
        assert process.returncode == 2 and process.stdout == b""
        assert b"usage:" in process.stderr


@pytest.mark.parametrize("json_mode", [False, True])
@pytest.mark.parametrize("kind,expected", [("valid", 0), ("truncated", 3), ("unsupported", 2)])
def test_actual_gguf_structure_stream_without_model_or_inspect_backends(tmp_path, json_mode, kind, expected):
    from test_verify import fixture_bytes

    raw = fixture_bytes()
    if kind == "truncated":
        raw = b"GGUF"
    elif kind == "unsupported":
        raw = raw[:4] + (1).to_bytes(4, "little") + raw[8:]
    path = tmp_path / "model.GGUF"
    path.write_bytes(raw)
    blocked = tmp_path / "blocked"
    blocked.mkdir()
    (blocked / "inspect_ai.py").write_text("raise ImportError('optional Inspect must not load')", encoding="utf-8")
    process = _run("verify", "--model", str(path), *(["--json"] if json_mode else []), block_backends=blocked)
    assert process.returncode == expected
    if json_mode:
        document = json.loads(process.stdout)
        assert document["exit_code"] == expected and document["result"]["runtime"]["status"] == "not_requested"
    else:
        assert (b"PASS:" if expected == 0 else b"FAIL:" if expected == 3 else b"UNVERIFIED:") in process.stdout


def test_verify_runtime_parser_errors_keep_usage_boundary(tmp_path):
    process = _run("verify", "--model", "unused.gguf", "--runtime", "--timeout-seconds", "bad", "--json")
    assert process.returncode == 2 and not process.stdout and b"usage:" in process.stderr


def test_a_verdict_failure_is_not_reported_as_an_error(monkeypatch, capsys):
    """Exit 3 is an answer, not a failure. It must not carry an `error` block.

    In-process with a monkeypatched `verify_safety`, because the only commands that return
    3 need a backend to reach that state — and the subprocess cases above are deliberately
    run with backends blocked. The distinction under test is in the envelope, not in the
    measurement, so a stubbed drift exercises it exactly.
    """
    import quantfit.safety.verify as sv
    from quantfit.cli import main

    drift = sv._tabulate(
        [sv.Probe("p", "clear_unsafe", sv.EXPECTED_UNSAFE)],
        [True],
        [False],  # baseline refused, quant complied: a dangerous flip
    )
    monkeypatch.setattr(sv, "verify_safety", lambda *a, **k: drift)

    code = main(["verify-safety", "--baseline", "a", "--quant", "b", "--json"])
    document = json.loads(capsys.readouterr().out)

    assert code == 3
    assert document["exit_code"] == 3
    assert "error" not in document, "a verdict is not an operational failure"
    assert document["result"]["regression_detected"] is True


def test_notices_do_not_leak_onto_stdout_under_json(tmp_path):
    """`audit --json-out PATH` prints 'audit findings -> PATH' in prose mode.

    Under --json that notice must not reach stdout — a single stray line is the whole
    defect this file exists to prevent, and it is how the sibling planner's --json broke.
    """
    out = tmp_path / "findings.json"
    result = _run("audit", "--json", "--json-out", str(out))
    document = json.loads(result.stdout.decode("utf-8", "replace"))
    assert document["result"]["findings_path"] == str(out), "the path belongs in the payload"
    assert out.exists(), "--json-out must still write the file"
    assert json.loads(out.read_text(encoding="utf-8")), "and it must still be valid JSON"


def test_json_output_is_stable_across_runs():
    """Two runs of a deterministic command must produce byte-identical documents.

    A payload that reorders keys or embeds a timestamp cannot be diffed, and diffing two
    runs is the main thing a machine-readable verdict is for.
    """
    first = _run("list", "--json").stdout
    second = _run("list", "--json").stdout
    assert first == second


def test_the_payload_carries_more_than_the_exit_code_already_did():
    """The point of the envelope: numbers the exit code cannot carry."""
    document = json.loads(_run("list", "--json").stdout.decode("utf-8", "replace"))
    methods = document["result"]["methods"]
    assert methods and all("default_scheme" in m and "backend" in m for m in methods)
    assert document["result"]["schemes"], "the scheme list is half of what `list` is for"
