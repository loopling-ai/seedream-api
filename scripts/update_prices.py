#!/usr/bin/env python3
"""Rewrite the price tables in Markdown files from loopling's public model catalog.

    python3 scripts/update_prices.py README.md [more.md ...]

Reads https://loopling.ai/v1/models (no key needed) and rewrites every block between
`<!-- prices:start KIND key=value ... -->` and `<!-- prices:end -->`. Text outside the
markers is never touched. A file is written only when a figure changed; the date in a
block moves only then, so a second run with the same catalog changes nothing.

An image model (`type: "image"`) is priced per image, by size: `pricing.usd_payg_per_image`
and `pricing.volume_tiers[].usd_payg_per_image`. Where reference images are charged, each one
adds `usd_payg_per_reference_image`, after the first `included_reference_images`. Its kinds:
  ladder    models=id,id,...         A row a model and size: the official price, then ours at every volume tier.
  limits    models=id,id,...         A row a model: its id, sizes, aspect ratios and reference images.
  thousand  models=id,id,... size=S  A row a model: what 1, 100 and 1,000 images of a size cost.
  line      model=id                 One sentence: the pay-as-you-go price per image, by size.
  rate      model=id size=S [tier=T] One price per image, pay as you go or at a volume tier (`volume_5k`, ...).
  reference model=id [tier=T]        What each charged reference image adds.
  below     model=id [tier=T]        How far under the official price a tier is: `23%`.
  cost      model=id size=S images=N [references=R]
                                     What N images cost, each with R references: their exact sum, rounded up to the cent once.
  each      model=id size=S references=R
                                     The exact price of one image with R references.
  per       model=id size=S usd=D    How many images D dollars buy, pay as you go.
  sizes     model=id                 The sizes on sale, in words: `1.5K` and `2K`.
  ratios    model=id                 The aspect ratios, as code: `1:1`, `16:9`, ...
  refs      model=id                 The most reference images one request takes.
  refbytes  model=id                 What all of one request's references may weigh, in MB.
  chars     model=id                 The longest prompt, in characters.

Video models (`type: "video"`, priced per second) are read for one kind:
  siblings  self=none [omit=node,film]
                                     Every video model on the same key, its price per second at its
                                     first resolution and where its code lives.

The official price is the maker's own, kept in `OFFICIAL` with the day it was read: the catalog holds ours alone. The
ladder shows it only while every price in the row is still that official price times the tier's `list_multiplier`,
rounded down at four decimals: when the official price moves and ours with it, the column goes by itself.

A model of any other type is left out. Standard library only. Exits non-zero, writing nothing,
when the catalog cannot be read or lacks a model a block names: every table stays as it was.
"""

from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import json
import math
import re
import sys
import urllib.request

CATALOG_URL = "https://loopling.ai/v1/models"
USER_AGENT = "loopling-price-tables/1.0 (GitHub Actions; +https://github.com/loopling-ai)"
RES_ORDER = ["480p", "720p", "1080p", "4k"]
SIZE_ORDER = ["1K", "1.5K", "2K", "3K", "4K", "8K"]
# The maker's own API price per image, and per charged reference image, read on OFFICIAL_DAY. For Seedream 5.0 Pro it is the
# price of single-image generation.
OFFICIAL_DAY = "December 25, 2026"
OFFICIAL = {
    "seedream-5.5": {"1.5K": 0.02, "2K": 0.035, "3K": 0.079, "reference": 0.008},
    "seedream-5.0-pro": {"1.5K": 0.045, "2K": 0.09, "reference": 0.003},
    "seedream-5.0-flash": {"1.5K": 0.018, "2K": 0.018},
    "seedream-5.0-lite": {"2K": 0.035, "4K": 0.035},
    "seedream-4.5": {"2K": 0.04, "4K": 0.04},
}
BLOCK = re.compile(r"<!-- prices:start ([^>]*?) -->(.*?)<!-- prices:end -->", re.S)
DATE_IN_BLOCK = re.compile(r"read on ([A-Z][a-z]+ \d{1,2}, \d{4})")


class CatalogError(RuntimeError):
    pass


def fetch_catalog(url: str = CATALOG_URL) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def positive_prices(prices: object) -> bool:
    return isinstance(prices, dict) and bool(prices) and all(
        isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0 for v in prices.values())


def models_by_id(catalog: dict) -> dict:
    """Video models with a usable price per second and image models with a usable price per image, by id.

    An image model priced another way (by its tokens) and a model of another type are left out; a video model
    without a usable price per second stops the run, as it does in every sibling repository."""
    data = catalog.get("data") if isinstance(catalog, dict) else None
    if not isinstance(data, list) or not data:
        raise CatalogError("the catalog has no models")
    out = {}
    for m in data:
        kind = m.get("type", "video")
        pricing = m.get("pricing") or {}
        if kind == "video":
            if not positive_prices(pricing.get("usd_payg_per_second")):
                raise CatalogError(f"{m.get('id')}: no usable price per second")
        elif kind == "image":
            if "usd_payg_per_image" not in pricing:
                continue
            if not positive_prices(pricing["usd_payg_per_image"]):
                raise CatalogError(f"{m.get('id')}: no usable price per image")
        else:
            continue
        out[m["id"]] = m
    return out


def usd(value: float, places: int = 4) -> str:
    return f"${value:,.{places}f}"


def res_label(res: str) -> str:
    return "4K" if res == "4k" else res


def human_date(day: dt.date) -> str:
    return f"{day.strftime('%B')} {day.day}, {day.year}"


def joined(parts: list[str]) -> str:
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def source_line(day: str) -> str:
    return f"From [`/v1/models`]({CATALOG_URL}), read on {day}."


# ─── Image models: one price an image, by size ─────────────────────


def image_prices(model: dict, tier: str = "") -> dict:
    """The model's price per image by size: pay as you go, or at the named volume tier."""
    pricing = model["pricing"]
    if not tier or tier == "standard":
        return pricing["usd_payg_per_image"]
    for t in pricing.get("volume_tiers") or []:
        if t.get("tier") == tier and positive_prices(t.get("usd_payg_per_image")):
            return t["usd_payg_per_image"]
    raise CatalogError(f"{model['id']}: no price per image at tier {tier!r}")


def sizes_of(model: dict) -> list[str]:
    prices = model["pricing"]["usd_payg_per_image"]
    return [s for s in SIZE_ORDER if s in prices]


def image_model(model: dict) -> dict:
    if model.get("type") != "image":
        raise CatalogError(f"{model['id']}: not an image model")
    return model


def constraint(model: dict, key: str) -> int:
    value = (model.get("constraints") or {}).get(key)
    if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
        raise CatalogError(f"{model['id']}: no {key}")
    return value


def tiers_of(model: dict) -> list[dict]:
    """The model's volume tiers, pay as you go first, each with a usable price per image."""
    tiers = model["pricing"].get("volume_tiers") or []
    if not tiers:
        raise CatalogError(f"{model['id']}: no volume tiers")
    for t in tiers:
        if not positive_prices(t.get("usd_payg_per_image")):
            raise CatalogError(f"{model['id']}: tier {t.get('tier')!r} has no usable price per image")
    return sorted(tiers, key=lambda t: t.get("from_usd_topups_30d", 0))


def reference_price(model: dict, tier: str = "") -> float:
    """What each charged reference image adds, pay as you go or at a tier; 0 when references are included."""
    pricing = model["pricing"]
    source = pricing
    if tier and tier != "standard":
        source = next((t for t in pricing.get("volume_tiers") or [] if t.get("tier") == tier), None)
        if source is None:
            raise CatalogError(f"{model['id']}: no tier {tier!r}")
    value = source.get("usd_payg_per_reference_image", 0)
    if not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0:
        raise CatalogError(f"{model['id']}: no usable price per reference image")
    return value


def included_references(model: dict) -> int:
    value = model["pricing"].get("included_reference_images", 0)
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise CatalogError(f"{model['id']}: no usable count of included reference images")
    return value


def tier_name(tier: dict) -> str:
    start = tier.get("from_usd_topups_30d", 0)
    return "Pay as you go" if not start else f"From ${start:,.0f}"


def follows(official: float, tiers: list[dict], prices: list[float]) -> bool:
    """Whether each tier's price is the official one times its multiplier, rounded down at four decimals."""
    return all(
        isinstance(t.get("list_multiplier"), (int, float))
        and math.floor(round(official * t["list_multiplier"] * 10_000, 6)) == round(price * 10_000)
        for t, price in zip(tiers, prices)
    )


def ladder_rows(model: dict) -> list[tuple[str, float | None, list[float]]]:
    """A model's rows: (`1.5K or 2K`, the official price, ours at every tier). Sizes at one price share a row."""
    tiers = tiers_of(model)
    official = OFFICIAL.get(model["id"], {})
    grouped: list[tuple[list[str], float | None, list[float]]] = []
    for size in sizes_of(model):
        prices = [t["usd_payg_per_image"][size] for t in tiers]
        listed = official.get(size)
        if grouped and grouped[-1][2] == prices and grouped[-1][1] == listed:
            grouped[-1][0].append(size)
        else:
            grouped.append(([size], listed, prices))
    rows = [(" or ".join(sizes), listed, prices) for sizes, listed, prices in grouped]
    if reference_price(model):
        free = included_references(model)
        name = "each reference" if not free else "each reference after the first" + ("" if free == 1 else f" {free}")
        rows.append((name, official.get("reference"), [reference_price(model, t["tier"]) for t in tiers]))
    return rows


def render_ladder(models: list[dict], day: str) -> str:
    tiers = tiers_of(models[0])
    names = [tier_name(t) for t in tiers]
    rows = []
    for m in models:
        if [tier_name(t) for t in tiers_of(m)] != names:
            raise CatalogError(f"{m['id']}: its volume tiers are not {models[0]['id']}'s")
        rows += [(m.get("label", m["id"]), tiers_of(m), *row) for row in ladder_rows(m)]
    listed = all(official is not None and follows(official, own, prices) for _, own, _, official, prices in rows)
    head = ["Model", "Size", *(["Official"] if listed else []), *names]
    out = ["| " + " | ".join(head) + " |", "| --- | --- | " + " | ".join("---:" for _ in head[2:]) + " |"]
    for label, _, size, official, prices in rows:
        out.append("| " + " | ".join([label, size, *([usd(official)] if listed else []), *(usd(p) for p in prices)]) + " |")
    note = "US dollars per image, by what the account paid in top-ups in the last 30 days. The prompt is included, and so are reference images where no line gives them a price."
    if listed:
        note += f" Official prices read {OFFICIAL_DAY}; for Seedream 5.0 Pro, the price of single-image generation."
    return "\n".join([*out, "", f"{note} {source_line(day)}"])


def render_limits(models: list[dict]) -> str:
    rows = ["| Model | `model` | Sizes | Aspect ratios | Reference images |", "| --- | --- | --- | --- | --- |"]
    for m in models:
        ratios = len((m.get("constraints") or {}).get("aspect_ratios") or [])
        rows.append(f"| {m.get('label', m['id'])} | `{m['id']}` | {', '.join(sizes_of(m))} | {ratios} | up to {constraint(m, 'max_reference_images')} |")
    return "\n".join(rows)


def render_thousand(models: list[dict], size: str, day: str) -> str:
    rows = [f"| Model | 1 image at {size} | 100 images | 1,000 images |", "| --- | ---: | ---: | ---: |"]
    for m in models:
        rows.append(f"| {m.get('label', m['id'])} | {render_image_rate(m, size)} | {render_image_cost(m, size, '100')} | {render_image_cost(m, size, '1000')} |")
    return "\n".join([*rows, "", f"Pay as you go, with no reference images. {source_line(day)}"])


def render_image_line(model: dict) -> str:
    prices = model["pricing"]["usd_payg_per_image"]
    sizes = sizes_of(model)
    if len({prices[s] for s in sizes}) == 1:  # one price whatever the size
        return f"{usd(prices[sizes[0]])} an image at {' or '.join(sizes)}"
    return joined([f"{usd(prices[s])} an image at {s}" if i == 0 else f"{usd(prices[s])} at {s}" for i, s in enumerate(sizes)])


def render_image_rate(model: dict, size: str, tier: str = "") -> str:
    prices = image_prices(model, tier)
    if size not in prices:
        raise CatalogError(f"{model['id']}: no price per image at {size}")
    return usd(prices[size])


def render_below(model: dict, tier: str = "standard") -> str:
    for t in model["pricing"].get("volume_tiers") or []:
        if t.get("tier") == tier and isinstance(t.get("list_multiplier"), (int, float)):
            return f"{round((1 - t['list_multiplier']) * 100)}%"
    raise CatalogError(f"{model['id']}: no list multiplier at tier {tier!r}")


def whole(value: str, what: str) -> int:
    if not value.isdigit() or int(value) < 1:
        raise CatalogError(f"{what} must be a whole number from 1, got {value!r}")
    return int(value)


def with_references(model: dict, size: str, references: int) -> float:
    """One image's exact price with so many references, pay as you go."""
    prices = model["pricing"]["usd_payg_per_image"]
    if size not in prices:
        raise CatalogError(f"{model['id']}: no price per image at {size}")
    if references > constraint(model, "max_reference_images"):
        raise CatalogError(f"{model['id']}: takes fewer than {references} references")
    charged = max(0, references - included_references(model))
    return round(prices[size] + charged * reference_price(model), 6)


def render_image_cost(model: dict, size: str, images: str, references: str = "0") -> str:
    """What N images cost, pay as you go: the balance counts whole cents and carries what each image's rounding up
    overpaid to the next, so N images cost their exact sum, rounded up to the cent once."""
    count = whole(images, "images")
    cents = math.ceil(round(with_references(model, size, int(references)) * count * 100, 6))
    return usd(cents / 100, 2)


def render_per(model: dict, size: str, dollars: str) -> str:
    """How many images a sum buys, pay as you go: the most whose exact sum, rounded up to the cent, fits in it."""
    budget = whole(dollars, "usd")
    prices = model["pricing"]["usd_payg_per_image"]
    if size not in prices:
        raise CatalogError(f"{model['id']}: no price per image at {size}")
    micro = round(prices[size] * 1_000_000)
    count = (budget * 1_000_000) // micro
    while count and math.ceil(count * micro / 10_000) > budget * 100:
        count -= 1
    return f"{count:,}"


def render_ratios(model: dict) -> str:
    ratios = (model.get("constraints") or {}).get("aspect_ratios") or []
    if not ratios:
        raise CatalogError(f"{model['id']}: no aspect ratios")
    return ", ".join(f"`{r}`" for r in ratios)


def render_refbytes(model: dict) -> str:
    c = model.get("constraints") or {}
    total = c.get("max_total_reference_bytes") or c.get("max_reference_bytes")
    if not isinstance(total, int) or isinstance(total, bool) or total <= 0:
        raise CatalogError(f"{model['id']}: no reference byte limit")
    mb = total / (1024 * 1024)
    return f"{mb:g} MB"


# ─── Video models: the siblings on the same key ────────────────────

ORG = "https://github.com/loopling-ai"
MODEL_PAGE = "https://loopling.ai/developers/models"
# Where a model's examples live. The catalog does not say, so it is kept here; the first pattern that matches wins.
# A model with no entry links its model page, so a new one is listed the day the catalog lists it.
REPO_OF = (
    ("seedance-2.6*", "seedance-2.6-api"),
    ("seedance-2.0*", "seedance-2.0-api"),
    ("seedance-*", "seedance-2.5-api"),
    ("kling-4.5", "kling-4.5-api"),
    ("kling-4.0", "kling-4.0-api"),
    ("pixverse-v7", "pixverse-v7-api"),
    ("muse-video-2", "muse-video-2-api"),
    ("happywan", "happywan-api"),
    ("magi-2", "magi-2-api"),
)
NODE_REPO = "comfyui-loopling-video"
FILM_REPO = "ai-film-generator-api"


def code_link(model_id: str) -> str:
    for pattern, repo in REPO_OF:
        if fnmatch.fnmatchcase(model_id, pattern):
            return f"[{repo}]({ORG}/{repo})"
    return f"[Model page]({MODEL_PAGE}/{model_id})"


def length_of(model: dict) -> str:
    d = (model.get("constraints") or {}).get("duration_seconds") or {}
    return f"{d['min']}–{d['max']} s" if "min" in d and "max" in d else "–"


def render_siblings(models: list[dict], own: str, day: str, omit: str = "") -> str:
    """Every video model the key also reaches (`own`: an id or `prefix-*` to leave out, or `none`)."""
    left_out = set(filter(None, omit.split(",")))
    if left_out - {"node", "film"}:
        raise CatalogError(f"unknown omit {omit!r}")
    others = [m for m in models if m.get("type", "video") == "video" and (own == "none" or not fnmatch.fnmatchcase(m["id"], own))]
    if not others:
        raise CatalogError("the catalog lists no video model")
    rows = []
    for m in others:
        prices = m["pricing"]["usd_payg_per_second"]
        first = [r for r in RES_ORDER if r in prices][0]
        rows.append(f"| {m.get('label', m['id'])} | `{m['id']}` | {usd(prices[first])} at {res_label(first)} | {length_of(m)} | {code_link(m['id'])} |")
    tail = []
    if "node" not in left_out:
        tail.append(f"All of them as ComfyUI nodes: [{NODE_REPO}]({ORG}/{NODE_REPO}).")
    if "film" not in left_out:
        tail.append(f"The finished film from your script or a brief, on the same key: [loopling 1.1]({ORG}/{FILM_REPO}).")
    tail.append(source_line(day))
    return "\n".join([
        "| Model | `model` | From, per second | Length | Code |",
        "| --- | --- | ---: | --- | --- |",
        *rows,
        "",
        " ".join(tail),
    ])


# ─── Blocks ────────────────────────────────────────────────────────


def parse_params(spec: str) -> tuple[str, dict]:
    kind, *rest = spec.split()
    return kind, dict(p.split("=", 1) for p in rest)


def render_block(spec: str, catalog: dict, day: str) -> str:
    kind, params = parse_params(spec)

    def one(model_id: str) -> dict:
        if model_id not in catalog:
            raise CatalogError(f"{CATALOG_URL} does not list {model_id!r} (yet)")
        return image_model(catalog[model_id])

    def many() -> list[dict]:
        return [one(i) for i in params["models"].split(",")]

    if kind == "ladder":
        return render_ladder(many(), day)
    if kind == "limits":
        return render_limits(many())
    if kind == "thousand":
        return render_thousand(many(), params["size"], day)
    if kind == "line":
        return render_image_line(one(params["model"]))
    if kind == "rate":
        return render_image_rate(one(params["model"]), params["size"], params.get("tier", ""))
    if kind == "below":
        return render_below(one(params["model"]), params.get("tier", "standard"))
    if kind == "cost":
        return render_image_cost(one(params["model"]), params["size"], params["images"], params.get("references", "0"))
    if kind == "each":
        return usd(with_references(one(params["model"]), params["size"], int(params["references"])))
    if kind == "reference":
        return usd(reference_price(one(params["model"]), params.get("tier", "")))
    if kind == "per":
        return render_per(one(params["model"]), params["size"], params["usd"])
    if kind == "sizes":
        return joined([f"`{s}`" for s in sizes_of(one(params["model"]))])
    if kind == "ratios":
        return render_ratios(one(params["model"]))
    if kind == "refs":
        return str(constraint(one(params["model"]), "max_reference_images"))
    if kind == "refbytes":
        return render_refbytes(one(params["model"]))
    if kind == "chars":
        return f"{constraint(one(params['model']), 'max_prompt_chars'):,}"
    if kind == "siblings":
        return render_siblings(list(catalog.values()), params["self"], day, params.get("omit", ""))
    raise CatalogError(f"unknown block kind {kind!r}")


def rewrite(text: str, catalog: dict, day: str, keep_dates: bool) -> str:
    def sub(match: re.Match) -> str:
        spec, inner = match.group(1), match.group(2)
        when = day
        if keep_dates:
            found = DATE_IN_BLOCK.search(inner)
            when = found.group(1) if found else day
        body = render_block(spec, catalog, when)
        if inner.startswith("\n"):  # a block on its own lines
            body = f"\n{body}\n"
        return f"<!-- prices:start {spec} -->{body}<!-- prices:end -->"

    return BLOCK.sub(sub, text)


def update_file(path: str, catalog: dict, today: str) -> bool:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if not BLOCK.search(text):
        print(f"{path}: no price blocks")
        return False
    # Same figures, old dates: nothing to write.
    if rewrite(text, catalog, today, keep_dates=True) == text:
        print(f"{path}: no figure changed")
        return False
    with open(path, "w", encoding="utf-8") as f:
        f.write(rewrite(text, catalog, today, keep_dates=False))
    print(f"{path}: prices rewritten, dated {today}")
    return True


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--catalog", help="read the catalog from this JSON file instead of the live URL")
    ap.add_argument("--date", help="the date to stamp, YYYY-MM-DD (default: today, UTC)")
    args = ap.parse_args(argv)
    try:
        if args.catalog:
            with open(args.catalog, encoding="utf-8") as f:
                raw = json.load(f)
        else:
            raw = fetch_catalog()
        catalog = models_by_id(raw)
        day = dt.date.fromisoformat(args.date) if args.date else dt.datetime.now(dt.timezone.utc).date()
        today = human_date(day)
        # Render every file before writing any, so a bad catalog leaves all of them as they were.
        for path in args.files:
            with open(path, encoding="utf-8") as f:
                rewrite(f.read(), catalog, today, keep_dates=False)
    except (OSError, ValueError, KeyError, CatalogError) as err:
        print(f"Price tables left as they were: {err}", file=sys.stderr)
        return 1
    for path in args.files:
        update_file(path, catalog, today)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
