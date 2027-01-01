#!/usr/bin/env python3
"""Rewrite the price tables in Markdown files from loopling's public model catalog.

    python3 scripts/update_prices.py README.md [more.md ...]

Reads https://loopling.ai/v1/models (no key needed) and rewrites every block between
`<!-- prices:start KIND key=value ... -->` and `<!-- prices:end -->`. Text outside the
markers is never touched. A file is written only when a figure changed or a new month
began; the date in a block moves only then, so a second run that day changes nothing.

An image model (`type: "image"`) is priced per image, by size: `pricing.usd_payg_per_image`.
Where reference images are charged, each one adds `usd_payg_per_reference_image`, after the
first `included_reference_images`. Its kinds:
  official  models=id,id,...         A row a model and size: the official price, ours, and how far below it ours is.
  limits    models=id,id,...         A row a model: its id, sizes, aspect ratios and reference images.
  thousand  models=id,id,... size=S  A row a model: what 1, 100 and 1,000 images of a size cost.
  line      model=id                 One sentence: the price per image, by size.
  rate      model=id size=S          The price of one image of a size.
  reference model=id                 What each charged reference image adds.
  below     model=id                 How far below the official price ours is: `23%`.
  cost      model=id size=S images=N [references=R]
                                     What N images cost, each with R references: their exact sum, rounded up to the cent once.
  each      model=id size=S references=R
                                     The exact price of one image with R references.
  per       model=id size=S usd=D    How many images D dollars buy.
  sizes     model=id                 The sizes on sale, in words: `1.5K` and `2K`.
  ratios    model=id                 The aspect ratios, as code: `1:1`, `16:9`, ...
  refs      model=id                 The most reference images one request takes.
  refbytes  model=id                 What all of one request's references may weigh, in MB.
  chars     model=id                 The longest prompt, in characters.

Video models (`type: "video"`, priced per second) are read for one kind:
  siblings  self=none [omit=node,film]
                                     Every video model on the same key, its price per second at its
                                     first resolution and where its code lives.

The official price is the maker's own, kept in `OFFICIAL`: the catalog holds ours alone.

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
# The maker's own API price per image, and per charged reference image, read again on January 1, 2027. For Seedream 5.0 Pro it is the
# price of single-image generation.
OFFICIAL = {
    "seedream-5.5": {"1.5K": 0.02, "2K": 0.035, "3K": 0.079, "reference": 0.008},
    "seedream-5.0-pro": {"1.5K": 0.045, "2K": 0.09, "reference": 0.003},
    "seedream-5.0-flash": {"1.5K": 0.018, "2K": 0.018},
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


def reference_price(model: dict) -> float:
    """What each charged reference image adds; 0 when references are included."""
    value = model["pricing"].get("usd_payg_per_reference_image", 0)
    if not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0:
        raise CatalogError(f"{model['id']}: no usable price per reference image")
    return value


def included_references(model: dict) -> int:
    value = model["pricing"].get("included_reference_images", 0)
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise CatalogError(f"{model['id']}: no usable count of included reference images")
    return value


def percent_below(ours: float, theirs: float) -> int:
    """Whole percent, rounded down. (A tenth of a point of room: both prices are rounded to four places.)"""
    return math.floor((1 - ours / theirs) * 100 + 0.1)


def official_rows(model: dict) -> list[tuple[str, float, float]]:
    """A model's rows: (`1.5K or 2K`, the official price, ours). Sizes at one price share a row."""
    theirs, prices = OFFICIAL.get(model["id"], {}), model["pricing"]["usd_payg_per_image"]
    missing = [s for s in sizes_of(model) if s not in theirs]
    if missing or (reference_price(model) and "reference" not in theirs):
        raise CatalogError(f"{model['id']}: no official price at {', '.join(missing) or 'a reference image'}")
    grouped: list[tuple[list[str], float, float]] = []
    for size in sizes_of(model):
        if grouped and grouped[-1][1:] == (theirs[size], prices[size]):
            grouped[-1][0].append(size)
        else:
            grouped.append(([size], theirs[size], prices[size]))
    rows = [(" or ".join(sizes), official, ours) for sizes, official, ours in grouped]
    if reference_price(model):
        free = included_references(model)
        name = "each reference" if not free else "each reference after the first" + ("" if free == 1 else f" {free}")
        rows.append((name, theirs["reference"], reference_price(model)))
    return rows


def render_official(models: list[dict], day: str) -> str:
    rows = []
    for m in models:
        for size, official, ours in official_rows(m):
            gap = percent_below(ours, official)
            rows.append(f"| {m.get('label', m['id'])} | {size} | {usd(official)} | {usd(ours)} | " + (f"{gap}%" if gap > 0 else "–") + " |")
    return "\n".join([
        "| Model | Size | Official price | loopling | Below official |",
        "| --- | --- | ---: | ---: | ---: |",
        *rows, "",
        "US dollars per image. The prompt is included, and so are reference images where no line gives them a price. "
        f"Ours from [`/v1/models`]({CATALOG_URL}), read on {day}; the official prices from the maker's own page, for Seedream 5.0 Pro that of single-image generation.",
    ])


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
    return "\n".join([*rows, "", f"With no reference images. {source_line(day)}"])


def render_image_line(model: dict) -> str:
    prices = model["pricing"]["usd_payg_per_image"]
    sizes = sizes_of(model)
    if len({prices[s] for s in sizes}) == 1:  # one price whatever the size
        return f"{usd(prices[sizes[0]])} an image at {' or '.join(sizes)}"
    return joined([f"{usd(prices[s])} an image at {s}" if i == 0 else f"{usd(prices[s])} at {s}" for i, s in enumerate(sizes)])


def render_image_rate(model: dict, size: str) -> str:
    prices = model["pricing"]["usd_payg_per_image"]
    if size not in prices:
        raise CatalogError(f"{model['id']}: no price per image at {size}")
    return usd(prices[size])


def render_below(model: dict) -> str:
    """How far below the official price an image is, whatever its size: `23%`."""
    gaps = {percent_below(ours, official) for size, official, ours in official_rows(model) if not size.startswith("each")}
    if min(gaps) <= 0:
        raise CatalogError(f"{model['id']}: not below the official price at every size")
    return f"{min(gaps)}%" if len(gaps) == 1 else f"{min(gaps)}% to {max(gaps)}%"


def whole(value: str, what: str) -> int:
    if not value.isdigit() or int(value) < 1:
        raise CatalogError(f"{what} must be a whole number from 1, got {value!r}")
    return int(value)


def with_references(model: dict, size: str, references: int) -> float:
    """One image's exact price with so many references."""
    prices = model["pricing"]["usd_payg_per_image"]
    if size not in prices:
        raise CatalogError(f"{model['id']}: no price per image at {size}")
    if references > constraint(model, "max_reference_images"):
        raise CatalogError(f"{model['id']}: takes fewer than {references} references")
    charged = max(0, references - included_references(model))
    return round(prices[size] + charged * reference_price(model), 6)


def render_image_cost(model: dict, size: str, images: str, references: str = "0") -> str:
    """What N images cost: the balance counts whole cents and carries what each image's rounding up
    overpaid to the next, so N images cost their exact sum, rounded up to the cent once."""
    count = whole(images, "images")
    cents = math.ceil(round(with_references(model, size, int(references)) * count * 100, 6))
    return usd(cents / 100, 2)


def render_per(model: dict, size: str, dollars: str) -> str:
    """How many images a sum buys: the most whose exact sum, rounded up to the cent, fits in it."""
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
    ("wan-3.0", "wan-3.0-api"),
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

    if kind == "official":
        return render_official(many(), day)
    if kind == "limits":
        return render_limits(many())
    if kind == "thousand":
        return render_thousand(many(), params["size"], day)
    if kind == "line":
        return render_image_line(one(params["model"]))
    if kind == "rate":
        return render_image_rate(one(params["model"]), params["size"])
    if kind == "below":
        return render_below(one(params["model"]))
    if kind == "cost":
        return render_image_cost(one(params["model"]), params["size"], params["images"], params.get("references", "0"))
    if kind == "each":
        return usd(with_references(one(params["model"]), params["size"], int(params["references"])))
    if kind == "reference":
        return usd(reference_price(one(params["model"])))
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


def month_turned(text: str, today: str) -> bool:
    """Whether a block still shows a day of an earlier month than `today` ("January 1, 2027")."""
    shown = [DATE_IN_BLOCK.search(block.group(2)) for block in BLOCK.finditer(text)]
    return any(day.group(1).split()[::2] != today.split()[::2] for day in shown if day)


def update_file(path: str, catalog: dict, today: str) -> bool:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if not BLOCK.search(text):
        print(f"{path}: no price blocks")
        return False
    # Same figures, and dates of this month: nothing to write.
    if rewrite(text, catalog, today, keep_dates=True) == text and not month_turned(text, today):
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
