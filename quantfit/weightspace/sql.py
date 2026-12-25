"""Execute a bounded subset of SELECT on synthetic in-memory fixtures only."""

from __future__ import annotations

import re
import sqlite3
from collections import Counter
from contextlib import closing

import numpy as np

from ._tensors import canonical, require, sha
from .codec import _public_io
from .drift import _Recurrent, _vocabulary, token_drift

_ARMS = ("donor", "recipient", "control")
_COL = r"(?:id|category|amount)"
_CATEGORY = r"[A-Za-z0-9 _-]{1,32}"
_SELECT = re.compile(
    rf"\s*SELECT\s+(?P<fields>\*|{_COL}(?:\s*,\s*{_COL}){{0,2}}|count\(\*\)|(?:sum|min|max)\(amount\))"
    rf"\s+FROM\s+items(?:\s+WHERE\s+(?P<key>{_COL})\s*(?P<op><=|>=|<>|=|<|>)\s*"
    rf"(?P<value>-?[0-9]{{1,10}}|'{_CATEGORY}'))?"
    rf"(?:\s+ORDER\s+BY\s+(?P<order>{_COL})(?:\s+(?P<direction>ASC|DESC))?)?\s*;?\s*",
    re.ASCII | re.IGNORECASE,
)
_EXHAUSTED = object()


def _int32(value):
    return type(value) is int and -(2**31) <= value < 2**31


def _fixture(db, rows):
    require(isinstance(rows, list) and 1 <= len(rows) <= 512, "expected 1 to 512 fixture rows")
    require(
        all(
            isinstance(row, (list, tuple))
            and len(row) == 3
            and _int32(row[0])
            and _int32(row[2])
            and isinstance(row[1], str)
            and re.fullmatch(_CATEGORY, row[1])
            for row in rows
        )
        and len({r[0] for r in rows}) == len(rows),
        "invalid synthetic items fixture",
    )
    db.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, category TEXT NOT NULL, amount INTEGER NOT NULL)")
    db.executemany("INSERT INTO items VALUES (?, ?, ?)", rows)
    db.commit()
    db.execute("PRAGMA query_only=ON")

    def authorize(action, table, function, _schema, _source):
        if (
            action == sqlite3.SQLITE_SELECT
            or (action == sqlite3.SQLITE_READ and table == "items")
            or (action == sqlite3.SQLITE_FUNCTION and function in {"count", "sum", "min", "max"})
        ):
            return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY

    db.set_authorizer(authorize)


def _execute(db, query, row_limit, step_limit):
    if query is _EXHAUSTED or (isinstance(query, str) and len(query) > 512):
        return "over_budget", None
    match = _SELECT.fullmatch(query) if isinstance(query, str) else None
    if not match:
        return "invalid", None
    # Build from grammar terminals only. No model-supplied SQL string goes to execute.
    fields = ",".join(part.strip().lower() for part in match["fields"].split(","))
    sql = f"SELECT {fields} FROM items"
    params = ()
    if key := match["key"]:
        raw = match["value"]
        if key.lower() == "category" and raw.startswith("'"):
            params = (raw[1:-1],)
        elif key.lower() != "category" and not raw.startswith("'") and _int32(int(raw)):
            params = (int(raw),)
        else:
            return "invalid", None
        sql += f" WHERE {key.lower()} {match['op']} ?"
    if order := match["order"]:
        sql += f" ORDER BY {order.lower()} {(match['direction'] or 'ASC').upper()}"
        if order.lower() != "id":
            sql += ", id ASC"
    steps = 0

    def progress():
        nonlocal steps
        steps += 1
        return steps > step_limit

    db.set_progress_handler(progress, 1)
    try:
        with closing(db.execute(sql, params)) as cursor:
            width = len(cursor.description)
            rows = cursor.fetchmany(row_limit + 1)
    except sqlite3.Error:
        return ("over_budget" if steps > step_limit else "invalid"), None
    finally:
        db.set_progress_handler(None, 0)
    return ("over_budget", None) if len(rows) > row_limit else ("valid", (width, rows, bool(order)))


def _matches(result, truth):
    if result is None or result[0] != truth[0]:
        return False
    return result[1] == truth[1] if truth[2] else Counter(result[1]) == Counter(truth[1])


def score_sql(rows, references, outputs, *, row_limit=64, step_limit=10000):
    """Measure exact result accuracy, preserving order when the reference requests it."""
    require(
        type(row_limit) is int and 1 <= row_limit <= 512 and type(step_limit) is int and 1 <= step_limit <= 100000,
        "invalid row or execution step limit",
    )
    require(isinstance(references, list) and 1 <= len(references) <= 128, "expected 1 to 128 reference queries")
    require(
        isinstance(outputs, dict)
        and outputs.keys() == set(_ARMS)
        and all(isinstance(v, list) and len(v) == len(references) for v in outputs.values()),
        "expected one output per case for each arm",
    )
    arms = {}
    paired = {}
    with closing(sqlite3.connect(":memory:", cached_statements=0)) as db:
        _fixture(db, rows)
        expected = []
        for reference in references:
            status, result = _execute(db, reference, row_limit, step_limit)
            require(status == "valid", "invalid or over-budget reference query")
            expected.append(result)
        for arm in _ARMS:
            success = []
            counts = Counter()
            for output, truth in zip(outputs[arm], expected):
                status, result = _execute(db, output, row_limit, step_limit)
                counts[status] += 1
                success.append(_matches(result, truth))
            correct = sum(success)
            arms[arm] = {
                "cases": len(success),
                "correct": correct,
                "accuracy": correct / len(success),
                "invalid": counts["invalid"],
                "over_budget": counts["over_budget"],
            }
            if arm == "donor":
                baseline = success
            else:
                paired[arm] = {
                    "lost": sum(a and not b for a, b in zip(baseline, success)),
                    "gained": sum(b and not a for a, b in zip(baseline, success)),
                }
    return {
        "schema": "sql-execution/v1",
        "fixture_sha256": sha(canonical([rows, references])),
        "sqlite_version": sqlite3.sqlite_version,
        "row_limit": row_limit,
        "step_limit": step_limit,
        "arms": arms,
        "paired": paired,
    }


def _generate(model, prefix, tokens, eos_id, max_tokens):
    state = np.zeros(len(model.recurrent))
    with np.errstate(over="ignore", invalid="ignore"):

        def advance(i):
            h = model.embedding[i] + state @ model.recurrent
            require(np.isfinite(h).all(), "nonfinite recurrent state")
            return np.tanh(h)

        for i in prefix:
            state = advance(i)
        words = []
        for _ in range(max_tokens):
            logits = state @ model.projection + model.bias
            require(np.isfinite(logits).all(), "nonfinite model logits")
            token = int(np.argmax(logits))
            if token == eos_id:
                return "".join(words)
            words.append(tokens[token])
            state = advance(token)
    return _EXHAUSTED


@_public_io
def sql_drift(donor, recipient, control, *, rows, cases, vocab, eos_id, max_tokens=32, row_limit=64, step_limit=10000):
    """Generate SQL autoregressively, and separately compare teacher-forced token distributions."""
    _vocabulary(vocab)
    require(len(vocab) <= 512 and max(map(len, vocab)) <= 128, "vocabulary exceeds task limits")
    require(
        type(eos_id) is int and 0 <= eos_id < len(vocab) and type(max_tokens) is int and 1 <= max_tokens <= 64,
        "invalid EOS ID or decode budget",
    )
    require(isinstance(cases, list) and 1 <= len(cases) <= 128, "expected 1 to 128 SQL cases")
    tokens = {i: token for token, i in vocab.items()}
    batch = []
    references = []
    for case in cases:
        require(
            isinstance(case, dict)
            and case.keys() == {"prefix", "reference"}
            and all(
                isinstance(seq, list)
                and 1 <= len(seq) <= 64
                and all(type(i) is int and i in tokens and i != eos_id for i in seq)
                for seq in case.values()
            ),
            "invalid SQL case tokens",
        )
        references.append("".join(tokens[i] for i in case["reference"]))
        batch.append(case["prefix"] + case["reference"] + [eos_id])
    models = {arm: _Recurrent.load(source, len(vocab)) for arm, source in zip(_ARMS, (donor, recipient, control))}
    require(all(len(model.recurrent) <= 256 for model in models.values()), "hidden width exceeds task limit")
    outputs = {
        arm: [_generate(model, c["prefix"], tokens, eos_id, max_tokens) for c in cases] for arm, model in models.items()
    }
    result = score_sql(rows, references, outputs, row_limit=row_limit, step_limit=step_limit)
    width = max(map(len, batch))
    ids = [seq + [eos_id] * (width - len(seq)) for seq in batch]
    mask = [[1] * len(seq) + [0] * (width - len(seq)) for seq in batch]
    drift = {}
    for arm in ("recipient", "control"):
        stats = token_drift(
            models["donor"], models[arm], input_ids=ids, attention_mask=mask, donor_vocab=vocab, recipient_vocab=vocab
        )
        drift[arm] = {key: stats[key] for key in ("count", "mean_kl_nats", "alignment_sha256", "vocab_sha256")}
    return {
        **result,
        "token_drift": drift,
        "max_tokens": max_tokens,
        "eos_id": eos_id,
        "identities": {arm: model.identity for arm, model in models.items()},
    }
