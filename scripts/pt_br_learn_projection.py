"""Adapt the existing complete Brazilian Portuguese Learn drafts by stable ID."""
from knowledge_base import visitor_data
from preview_es_learn import FIELDS, GROUPS, SOURCE_SHA, check_header, load_projection, read, require


DRAFT_SOURCE = "29981b2361d742358d27376ccfda59b0e3e837ca"


def compile_learn(data_path, drafts):
    original = visitor_data(data_path)
    rows = {group: {row["id"]: row for row in original[group]} for group in GROUPS}
    overrides = {}
    concepts = read(drafts / "learn-concepts.json")
    faq = read(drafts / "learn-faq.json")
    labels = {**concepts["classificationLabels"], **concepts["categoryLabels"], **faq["categories"]}
    for group in ("faq", "practical_tips", "miranon_levels"):
        stem, count = GROUPS[group]
        source = read(drafts / (stem + ".json"))
        check_header(source, stem, with_digest=False, locale="pt-BR")
        require(source["sourcePath"] == "docs/website/knowledge-base.json"
                and source["sourceCommit"] == DRAFT_SOURCE
                and source.get("section", source.get("group")) == group,
                f"pt-BR Learn draft provenance changed: {stem}")
        entries = source["entries"]
        if group == "miranon_levels":
            require(len(entries) == len({e["id"] for e in entries}), "duplicate pt-BR Miranon entry")
            entries = {e["id"]: e for e in entries}
        require(set(entries) == rows[group].keys(), f"pt-BR Learn IDs changed: {group}")
        mapped = {}
        for ident, item in entries.items():
            exact = rows[group][ident]
            for key in ("sources", "related", "category", "number"):
                if key in item:
                    require(item[key] == exact.get(key), f"pt-BR Learn canonical metadata changed: {ident}/{key}")
            fields = item
            if group == "miranon_levels":
                fields = item["translation"]
                facts = {"color", "theme", "description", "classification", "provenance_layer"}
                require(set(item["source"]) == facts and set(fields) == facts,
                        f"pt-BR Miranon field inventory changed: {ident}")
                for key in facts:
                    require(item["source"][key] == exact[key], f"pt-BR Miranon English annotation changed: {ident}/{key}")
                    if key in {"color", "classification", "provenance_layer"}:
                        labels[exact[key]] = fields[key]
            else:
                require(set(item) - {"sources", "related", "category"} == FIELDS[group],
                        f"pt-BR Learn draft field inventory changed: {ident}")
            mapped[ident] = {field: fields[field] for field in FIELDS[group]}
        overrides[stem] = {**source, "sourceSha256": SOURCE_SHA, "group": group,
                           "sourceRecordCount": count, "translations": mapped}
    sources = read(drafts / "learn-sources.json")["translations"]
    for ident, row in rows["sources"].items():
        labels.setdefault(row["kind"], sources[ident]["kind"])
    extra = read(drafts / "learn-preview-messages.json")
    return load_projection(data_path, drafts, locale="pt-BR", sources=overrides,
                           label_file={**extra, "labels": labels})
