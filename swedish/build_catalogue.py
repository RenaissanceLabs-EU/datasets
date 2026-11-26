#!/usr/bin/env python3
"""Rebuild catalogue.csv and catalogue.jsonl from a local hfmeta index.

    python3 swedish/build_catalogue.py /path/to/hfmeta.db

The index comes from the hf-dataset-search skill:
https://github.com/RenaissanceLabs-EU/skills
A dataset counts as Swedish when it carries the Hub tag language:sv, or when its
id contains swedish, svensk, sweden, sverige, or sv as a separate part (-sv, _sv).
"""
import csv
import json
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NAME_MATCH = """(lower(id) LIKE '%swedish%' OR lower(id) LIKE '%svensk%' OR lower(id) LIKE '%sweden%'
  OR lower(id) LIKE '%sverige%' OR id LIKE '%-sv' OR id LIKE '%\\_sv' ESCAPE '\\'
  OR lower(id) LIKE '%-sv-%' OR lower(id) LIKE '%\\_sv\\_%' ESCAPE '\\')"""
TAGGED = "EXISTS(SELECT 1 FROM tags t WHERE t.rid=d.rid AND t.kind='language' AND t.value='sv')"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    db = sqlite3.connect("file:%s?mode=ro" % sys.argv[1], uri=True)
    db.row_factory = sqlite3.Row
    rows = db.execute(
        "SELECT d.*, %s AS tagged FROM datasets d WHERE d.disabled=0 AND (%s OR %s) "
        "ORDER BY d.downloads DESC, d.id" % (TAGGED, TAGGED, NAME_MATCH)).fetchall()

    def tags(rid, kind):
        return [r[0] for r in db.execute(
            "SELECT value FROM tags WHERE rid=? AND kind=? ORDER BY value", (rid, kind))]

    def text_bytes(d):
        """Uncompressed size of all splits, as reported by the viewer or the card."""
        for src in ("viewer", "card"):
            b = db.execute("SELECT sum(num_bytes) FROM splits WHERE rid=? AND source=?",
                           (d["rid"], src)).fetchone()[0]
            if b:
                return b
        return d["card_bytes"]

    fields = ["id", "url", "match", "swedish_focused", "n_languages", "rows", "rows_source",
              "bytes", "approx_tokens",
              "size_category", "license", "license_class", "gated", "shapes", "tasks", "modalities",
              "downloads", "likes", "created", "last_modified", "description"]
    with open(os.path.join(HERE, "catalogue.csv"), "w", newline="") as fc, \
            open(os.path.join(HERE, "catalogue.jsonl"), "w") as fj:
        w = csv.DictWriter(fc, fieldnames=fields)
        w.writeheader()
        for d in rows:
            rid = d["rid"]
            langs = tags(rid, "language")
            nbytes = text_bytes(d)
            mods, shps = tags(rid, "modality"), tags(rid, "shape")
            cols = [(r[0].lower(), (r[1] or "").lower()) for r in db.execute(
                "SELECT name, dtype FROM columns WHERE rid=?", (rid,))]
            # Bytes only say something about tokens when the dataset is text alone.
            media = (set(mods) & {"audio", "image", "video", "3d"}
                     or set(shps) & {"speech", "audio", "image", "image_text"}
                     or any(t in ("audio", "image", "video", "binary") or n in ("audio", "image")
                            for n, t in cols))
            rec = {
                "id": d["id"],
                "url": "https://huggingface.co/datasets/" + d["id"],
                "match": "tag" if d["tagged"] else "name",
                "swedish_focused": len(langs) <= 3,
                "n_languages": len(langs),
                "rows": d["viewer_rows"] if d["viewer_rows"] is not None else d["card_rows"],
                "rows_source": "viewer" if d["viewer_rows"] is not None else
                               "card" if d["card_rows"] is not None else "",
                # bytes / 4: a rough upper estimate. It counts every column and every
                # language, so metadata-heavy and multilingual datasets are overstated.
                "bytes": nbytes or "",
                "approx_tokens": nbytes // 4 if nbytes and not media else "",
                "size_category": d["size_category"] or "",
                "license": d["license"] or "",
                "license_class": d["license_class"],
                "gated": d["gated"],
                "shapes": tags(rid, "shape"),
                "tasks": tags(rid, "task"),
                "modalities": tags(rid, "modality"),
                "downloads": d["downloads"],
                "likes": d["likes"],
                "created": (d["created_at"] or "")[:10],
                "last_modified": (d["last_modified"] or "")[:10],
                "description": (d["description"] or "")[:300],
            }
            w.writerow({k: ";".join(v) if isinstance(v, list) else v for k, v in rec.items()})
            rec["languages"] = langs if len(langs) <= 12 else langs[:12] + ["+%d" % (len(langs) - 12)]
            rec["columns"] = {r[0]: r[1] for r in db.execute(
                "SELECT name, dtype FROM columns WHERE rid=? ORDER BY source DESC, name LIMIT 60", (rid,))}
            fj.write(json.dumps(rec, ensure_ascii=False) + "\n")
    crawl = db.execute("SELECT value FROM meta WHERE key='last_crawl'").fetchone()
    print("%d datasets written; index crawled %s" % (len(rows), crawl[0] if crawl else "?"))


if __name__ == "__main__":
    main()
