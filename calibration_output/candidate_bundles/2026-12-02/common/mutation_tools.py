"""Helpers for corrupting a copy of a candidate bundle, to test that a validator notices."""
import json
import pathlib
import shutil
import tempfile


def copy_bundle(src) -> pathlib.Path:
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="bundle_probe_"))
    for f in pathlib.Path(src).iterdir():
        if f.is_file():
            shutil.copy(f, tmp / f.name)
    return tmp


def edit(tmp, eid, fn, aggregate_name, *, in_file=True, in_aggregate=True):
    """Apply fn(entry) to one entry, in its own file and/or in the aggregate."""
    if in_file:
        path = tmp / f"{eid}.jsonl"
        e = json.loads(path.read_text(encoding="utf-8")); fn(e)
        path.write_text(json.dumps(e, ensure_ascii=False) + "\n", encoding="utf-8")
    if in_aggregate:
        path = tmp / aggregate_name
        rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines()]
        for row in rows:
            if row["metadata"]["entry_id"] == eid:
                fn(row)
        path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def edit_index(tmp, index_name, fn):
    path = tmp / index_name
    idx = json.loads(path.read_text(encoding="utf-8")); fn(idx)
    path.write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")


def cleanup(tmp):
    shutil.rmtree(tmp, ignore_errors=True)
