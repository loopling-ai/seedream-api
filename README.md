# Seedream API

Seedream 5.5 costs <!-- prices:start line model=seedream-5.5 -->$0.0154 an image at 1.5K, $0.0269 at 2K and $0.0608 at 3K<!-- prices:end -->, pay as you go. Seedream 5.0 Pro costs <!-- prices:start line model=seedream-5.0-pro -->$0.0346 an image at 1.5K and $0.0693 at 2K<!-- prices:end -->, Seedream 5.0 Flash <!-- prices:start line model=seedream-5.0-flash -->$0.0138 an image at 1.5K or 2K<!-- prices:end -->, Seedream 5.0 Lite <!-- prices:start line model=seedream-5.0-lite -->$0.0269 an image at 2K or 4K<!-- prices:end --> and Seedream 4.5 <!-- prices:start line model=seedream-4.5 -->$0.0308 an image at 2K or 4K<!-- prices:end -->. All five are <!-- prices:start below model=seedream-5.5 -->23%<!-- prices:end --> to <!-- prices:start below model=seedream-5.5 tier=volume_20k -->29%<!-- prices:end --> below the official price, depending on volume, and a failed image costs nothing.

**Same model. Less per image.**
Seedream 5.5, 5.0 Pro, 5.0 Flash, 5.0 Lite and 4.5 by REST API: a prompt, and up to 10 images to edit or combine, in; one image out, up to 4K. One key, three calls.

[In Claude Code, Codex and Cursor](#seedream-mcp-server-for-claude-code-codex-and-cursor) · [Get a key](https://loopling.ai/developers/keys) · [Every price](https://loopling.ai/developers/pricing) · [API docs](https://loopling.ai/developers/docs/images)

Model pages: [Seedream 5.5](https://loopling.ai/developers/models/seedream-5.5) · [5.0 Pro](https://loopling.ai/developers/models/seedream-5.0-pro) · [5.0 Flash](https://loopling.ai/developers/models/seedream-5.0-flash) · [5.0 Lite](https://loopling.ai/developers/models/seedream-5.0-lite) · [4.5](https://loopling.ai/developers/models/seedream-4.5)

## Seedream API price per image

<!-- prices:start ladder models=seedream-5.5,seedream-5.0-pro,seedream-5.0-flash,seedream-5.0-lite,seedream-4.5 -->
| Model | Size | Official | Pay as you go | From $1,000 | From $5,000 |
| --- | --- | ---: | ---: | ---: | ---: |
| Seedream 5.5 | 1.5K | $0.0200 | $0.0154 | $0.0148 | $0.0142 |
| Seedream 5.5 | 2K | $0.0350 | $0.0269 | $0.0259 | $0.0248 |
| Seedream 5.5 | 3K | $0.0790 | $0.0608 | $0.0584 | $0.0560 |
| Seedream 5.5 | each reference | $0.0080 | $0.0061 | $0.0059 | $0.0056 |
| Seedream 5.0 Pro | 1.5K | $0.0450 | $0.0346 | $0.0333 | $0.0319 |
| Seedream 5.0 Pro | 2K | $0.0900 | $0.0693 | $0.0666 | $0.0639 |
| Seedream 5.0 Pro | each reference after the first | $0.0030 | $0.0023 | $0.0022 | $0.0021 |
| Seedream 5.0 Flash | 1.5K or 2K | $0.0180 | $0.0138 | $0.0133 | $0.0127 |
| Seedream 5.0 Lite | 2K or 4K | $0.0350 | $0.0269 | $0.0259 | $0.0248 |
| Seedream 4.5 | 2K or 4K | $0.0400 | $0.0308 | $0.0296 | $0.0284 |

US dollars per image, by what the account paid in top-ups in the last 30 days. The prompt is included, and so are reference images where no line gives them a price. Official prices read December 25, 2026; for Seedream 5.0 Pro, the price of single-image generation. From [`/v1/models`](https://loopling.ai/v1/models), read on December 26, 2026.
<!-- prices:end -->

The same figures explained, with what an edit costs: [Seedream API pricing](https://loopling.ai/developers/guides/seedream-api-pricing).

What 100 and 1,000 images cost:

<!-- prices:start thousand models=seedream-5.5,seedream-5.0-pro,seedream-5.0-flash,seedream-5.0-lite,seedream-4.5 size=2K -->
| Model | 1 image at 2K | 100 images | 1,000 images |
| --- | ---: | ---: | ---: |
| Seedream 5.5 | $0.0269 | $2.69 | $26.90 |
| Seedream 5.0 Pro | $0.0693 | $6.93 | $69.30 |
| Seedream 5.0 Flash | $0.0138 | $1.38 | $13.80 |
| Seedream 5.0 Lite | $0.0269 | $2.69 | $26.90 |
| Seedream 4.5 | $0.0308 | $3.08 | $30.80 |

Pay as you go, with no reference images. From [`/v1/models`](https://loopling.ai/v1/models), read on December 26, 2026.
<!-- prices:end -->

Your balance counts whole cents, so each image charges a whole number of them, and what rounding up leaves over comes off your next image: together, your images cost their exact sum, rounded up to the cent once.

The live list, no key needed:

```bash
curl https://loopling.ai/v1/models
```

## Which Seedream model

<!-- prices:start limits models=seedream-5.5,seedream-5.0-pro,seedream-5.0-flash,seedream-5.0-lite,seedream-4.5 -->
| Model | `model` | Sizes | Aspect ratios | Reference images |
| --- | --- | --- | --- | --- |
| Seedream 5.5 | `seedream-5.5` | 1.5K, 2K, 3K | 8 | up to 10 |
| Seedream 5.0 Pro | `seedream-5.0-pro` | 1.5K, 2K | 9 | up to 10 |
| Seedream 5.0 Flash | `seedream-5.0-flash` | 1.5K, 2K | 8 | up to 10 |
| Seedream 5.0 Lite | `seedream-5.0-lite` | 2K, 4K | 8 | up to 6 |
| Seedream 4.5 | `seedream-4.5` | 2K, 4K | 8 | up to 6 |
<!-- prices:end -->

- **The lowest price:** `seedream-5.0-flash`, <!-- prices:start line model=seedream-5.0-flash -->$0.0138 an image at 1.5K or 2K<!-- prices:end -->, reference images included.
- **4K:** `seedream-5.0-lite` or `seedream-4.5`. On both, 4K costs what 2K does.
- **Drafts, then the final:** `seedream-5.5`, from <!-- prices:start rate model=seedream-5.5 size=1.5K -->$0.0154<!-- prices:end --> at 1.5K up to 3K.
- **Many reference images:** `seedream-5.0-pro` includes the first and charges less for each one after it. At 1.5K with 5 of them an image costs <!-- prices:start each model=seedream-5.0-pro size=1.5K references=5 -->$0.0438<!-- prices:end -->, against <!-- prices:start each model=seedream-5.5 size=1.5K references=5 -->$0.0459<!-- prices:end --> on `seedream-5.5`.

All five take the same request: only `model` changes.

## At a glance

| | Seedream |
| --- | --- |
| Endpoint | `POST /v1/images/generations`, answered `202` at once with an `img_…` id |
| Size | One of the model's own; `2K` when you leave it out |
| Aspect ratio | <!-- prices:start ratios model=seedream-5.5 -->`1:1`, `2:3`, `3:2`, `3:4`, `4:3`, `9:16`, `16:9`, `21:9`<!-- prices:end -->, and `9:21` on `seedream-5.0-pro`; `1:1` when you leave it out |
| Starts from | A prompt, or a prompt and images to edit or combine |
| Reference images | Up to <!-- prices:start refs model=seedream-5.5 -->10<!-- prices:end -->, or <!-- prices:start refs model=seedream-4.5 -->6<!-- prices:end --> on 5.0 Lite and 4.5: PNG, JPEG or WebP, <!-- prices:start refbytes model=seedream-5.5 -->24 MB<!-- prices:end --> in all, each a public `https` link or a file you uploaded |
| Prompt | Up to <!-- prices:start chars model=seedream-5.5 -->10,000<!-- prices:end --> characters |
| Out | One image a request, a JPEG or a PNG as the model made it: `content_type` says which |
| Kept | Until you delete it. `image.url` is valid for 7 days; read the generation again for a fresh one |
| Webhooks | `image.generation.succeeded` and `image.generation.failed` |
| At once | Up to 50 generations an account, images and videos together |

At `16:9`, `1.5K` is 1920 × 1080 pixels, `2K` 2560 × 1440, `3K` 3840 × 2160 and `4K` 5404 × 3040. Other ratios keep about as many pixels.

## What it does not take

Each of these answers `400` before anything is charged, with a sentence that says what to send instead.

- No size the model doesn't have (`invalid_size`): 4K is 5.0 Lite's and 4.5's, 3K is 5.5's.
- No ratio the model doesn't have, and no `auto` (`invalid_aspect_ratio`).
- One image a request: there is no `n`. A field that isn't listed answers `unknown_parameter`.
- No more reference images than the model takes (`invalid_references`).
- No prompt longer than 10,000 characters (`invalid_prompt`).
- No uploaded file that isn't a PNG, JPEG or WebP (`unsupported_reference_format`), and no files over 24 MB together (`reference_too_large`).

An image at a link is read once the generation starts: one that can't be used ends it as `failed` with `invalid_reference`, at no charge.

Every model's limits: [Models & pricing](https://loopling.ai/developers/docs/models).

## Quickstart

### Seedream MCP server for Claude Code, Codex and Cursor

Add our MCP server, sign in with your browser, and ask for an image in the chat, from words or from your own pictures. You need no API key, only one top-up, from $10.

```bash
claude mcp add --transport http --scope user loopling https://loopling.ai/mcp  # Claude Code
codex mcp add loopling --url https://loopling.ai/mcp  # Codex
```

Cursor, Gemini CLI, Claude's chat, and how to set what each may spend: [video and image generation MCP server](https://github.com/loopling-ai/video-generation-mcp).

### Seedream from your own code

You need a loopling account with one completed top-up, from $10, then a key from [API keys](https://loopling.ai/developers/keys). Set it as `LOOPLING_API_KEY`.

As pasted, each quickstart makes one 2K image on Seedream 5.5: <!-- prices:start rate model=seedream-5.5 size=2K -->$0.0269<!-- prices:end -->. Send `"model": "seedream-5.0-flash"` and it costs <!-- prices:start rate model=seedream-5.0-flash size=2K -->$0.0138<!-- prices:end -->.

### curl

```bash
# 1. Submit and keep the id (jq reads the JSON). The same Idempotency-Key never starts a second image.
R=$(curl -s https://loopling.ai/v1/images/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: lantern-$(date +%s)" \
  -d '{
    "model": "seedream-5.5",
    "prompt": "A paper lantern floating over a night harbour, warm light on the water, 35mm photograph",
    "size": "2K",
    "aspect_ratio": "16:9"
  }')
ID=$(echo "$R" | jq -r '.id // empty')
[ -n "$ID" ] || echo "$R"

# 2. Poll every 3 seconds while it is queued or running.
s=${ID:+queued}
while [ "$s" = queued ] || [ "$s" = running ]; do
  sleep 3
  G=$(curl -s https://loopling.ai/v1/images/generations/$ID \
    -H "Authorization: Bearer $LOOPLING_API_KEY")
  s=$(echo "$G" | jq -r '.status // .error.message')
done

# 3. Download the image (a JPEG or a PNG, as content_type says), or say how it ended.
if [ "$s" = succeeded ]; then
  [ "$(echo "$G" | jq -r '.image.content_type')" = image/png ] && OUT=lantern.png || OUT=lantern.jpg
  curl -fL https://loopling.ai/v1/images/generations/$ID/content \
    -H "Authorization: Bearer $LOOPLING_API_KEY" \
    -o "$OUT"
fi
[ -z "$ID" ] || [ "$s" = succeeded ] || echo "Generation $ID ended: $s"
```

`GET /v1/images/generations/{id}/content` answers `302` to the file, `409` before it is ready and `410` once it is closed or deleted.

### Python

Python 3.8 or later. Standard library only: no package to install.

```python
import json
import os
import time
import urllib.error
import urllib.request
import uuid

API = "https://loopling.ai/v1/images/generations"
KEY = os.environ["LOOPLING_API_KEY"]


def call(url, body=None, headers=None):
    """GET, or POST a JSON body; the answer as a dict, or the API's own sentence when it refuses."""
    request = urllib.request.Request(
        url,
        data=None if body is None else json.dumps(body).encode("utf-8"),
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json", **(headers or {})},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as answer:
            return json.load(answer)
    except urllib.error.HTTPError as err:
        text = err.read().decode("utf-8", "replace")
        try:
            text = json.loads(text)["error"]["message"]
        except (ValueError, KeyError, TypeError):
            pass
        raise SystemExit(f"HTTP {err.code}: {text}")


# 1. Submit. The same Idempotency-Key never starts a second image.
generation = call(
    API,
    {
        "model": "seedream-5.5",
        "prompt": "A paper lantern floating over a night harbour, warm light on the water, 35mm photograph",
        "size": "2K",
        "aspect_ratio": "16:9",
    },
    {"Idempotency-Key": str(uuid.uuid4())},
)

# 2. Poll every 3 seconds while it is queued or running.
while generation["status"] in ("queued", "running"):
    time.sleep(3)
    generation = call(f"{API}/{generation['id']}")
if generation["status"] != "succeeded":
    raise SystemExit((generation.get("error") or {}).get("message", generation["status"]))

# 3. Download. The link is valid for 7 days; the file is a JPEG or a PNG, as content_type says.
image = generation["image"]
name = "lantern.png" if image["content_type"] == "image/png" else "lantern.jpg"
with urllib.request.urlopen(image["url"], timeout=60) as file, open(name, "wb") as out:
    out.write(file.read())
print(f"{name}: {image['width']}×{image['height']}, ${generation['price_usd']}")
```

### Node

Node 18 or later. No package to install.

```javascript
import crypto from 'node:crypto'
import fs from 'node:fs'

const API = 'https://loopling.ai/v1/images/generations'
const key = process.env.LOOPLING_API_KEY
if (!key) throw new Error('Set LOOPLING_API_KEY first.')
const headers = { Authorization: `Bearer ${key}` }

// 1. Submit. The same Idempotency-Key never starts a second image.
const res = await fetch(API, {
  method: 'POST',
  headers: { ...headers, 'Content-Type': 'application/json', 'Idempotency-Key': crypto.randomUUID() },
  body: JSON.stringify({
    model: 'seedream-5.5',
    prompt: 'A paper lantern floating over a night harbour, warm light on the water, 35mm photograph',
    size: '2K',
    aspect_ratio: '16:9',
  }),
})
let gen = await res.json()
if (!res.ok) throw new Error(gen.error?.message ?? `HTTP ${res.status}`)

// 2. Poll every 3 seconds while it is queued or running.
while (gen.status === 'queued' || gen.status === 'running') {
  await new Promise((r) => setTimeout(r, 3000))
  const poll = await fetch(`${API}/${gen.id}`, { headers })
  gen = await poll.json()
  if (!poll.ok) throw new Error(gen.error?.message ?? `HTTP ${poll.status}`)
}
if (gen.status !== 'succeeded') throw new Error(gen.error?.message ?? gen.status)

// 3. Download. The link is valid for 7 days; the file is a JPEG or a PNG, as content_type says.
const name = gen.image.content_type === 'image/png' ? 'lantern.png' : 'lantern.jpg'
const file = await fetch(gen.image.url)
await fs.promises.writeFile(name, Buffer.from(await file.arrayBuffer()))
console.log(`${name}: ${gen.image.width}×${gen.image.height}, $${gen.price_usd}`)
```

### What a finished image reads

```json
{
  "id": "img_0b9f6c1e-5d3a-4c1b-9d57-2f1f4f0f7a10",
  "object": "image.generation",
  "status": "succeeded",
  "model": "seedream-5.5",
  "price_usd": 0.0269,
  "usd_payg_charged": 0.03,
  "usd_payg_credit": 0.0031,
  "image": {
    "url": "https://…",
    "expires_at": "2027-01-02T08:28:10.000Z",
    "content_type": "image/jpeg",
    "size_bytes": 2841034,
    "width": 2560,
    "height": 1440
  }
}
```

`price_usd` is the image's exact price; `usd_payg_charged` is the whole cents it took from your balance, and what rounding up leaves over comes off your next image. `usd_payg_credit` is what your account has left over after this image, a running balance: read the latest one, don't add them up.

### Edit and combine images, in Python

Send the images in `reference_images` and say in the prompt what to change, naming each one by its place: the first image, the second image. Say the shape you want in `aspect_ratio`: left out, it is `1:1`. This is the request in [`edit_image.py`](examples/edit_image.py), which polls and downloads as the quickstart does:

```python
generation = call(
    API,
    {
        "model": "seedream-5.0-flash",
        "prompt": "Put the white cat from the second image on a rock at the edge of the lake in the first image, sitting and looking at the water, in the first image's morning light. Keep the mountains and the lake as they are.",
        "reference_images": [
            "https://upload.wikimedia.org/wikipedia/commons/c/c5/Moraine_Lake_17092005.jpg",
            "https://upload.wikimedia.org/wikipedia/commons/a/a3/June_odd-eyed-cat.jpg",
        ],
        "size": "2K",
        "aspect_ratio": "3:2",
    },
    {"Idempotency-Key": str(uuid.uuid4())},
)
```

As pasted, one 2K image from two references: <!-- prices:start each model=seedream-5.0-flash size=2K references=2 -->$0.0138<!-- prices:end -->. The same request costs <!-- prices:start each model=seedream-5.5 size=2K references=2 -->$0.0391<!-- prices:end --> on Seedream 5.5 and <!-- prices:start each model=seedream-5.0-pro size=2K references=2 -->$0.0716<!-- prices:end --> on 5.0 Pro. The two photographs are public files on Wikimedia Commons; put your own links in their place.

### Webhooks

Add `"webhook_url": "https://…"` to the request and loopling posts the generation to your server the moment it ends: `image.generation.succeeded` with `data.image` and its link, or `image.generation.failed` with `data.error`. Each delivery is signed the Standard Webhooks way: [Webhooks](https://loopling.ai/developers/docs/webhooks).

## Failed images

A failed image reads `status: "failed"` with the reason in `error`, and costs nothing.

| `error.code` | What happened | Send it again? |
| --- | --- | --- |
| `invalid_reference` | A reference image couldn't be downloaded or read; `message` says which and why. | After you fix that image. |
| `provider_failed` | The model made no image: its content check refused the prompt or a reference, or it was busy. `message` says which. | If it was busy, in a minute. If it was refused, change the prompt or the image first. |
| `delivery_failed` | The image couldn't be delivered. | Yes. |
| `generation_interrupted` | The generation was cut off. | Yes. |

After a failed image, send it again under a new `Idempotency-Key`. The same request under the same key returns the image it started, never a second one: [Idempotency](https://loopling.ai/developers/docs/idempotency).

## Examples

The same code as files: [`quickstart.sh`](examples/quickstart.sh), [`quickstart.py`](examples/quickstart.py), [`quickstart.mjs`](examples/quickstart.mjs) and [`edit_image.py`](examples/edit_image.py).

## Questions

### What is Seedream?

Seedream is ByteDance's family of image models. Each makes one image from a prompt, or from a prompt and images of yours to edit or combine. On the loopling API the model ids are `seedream-5.5`, `seedream-5.0-pro`, `seedream-5.0-flash`, `seedream-5.0-lite` and `seedream-4.5`.

### How much does the Seedream 5.5 API cost per image?

Pay as you go, <!-- prices:start line model=seedream-5.5 -->$0.0154 an image at 1.5K, $0.0269 at 2K and $0.0608 at 3K<!-- prices:end -->, and <!-- prices:start reference model=seedream-5.5 -->$0.0061<!-- prices:end --> more for each reference image. A failed image costs nothing.

### How much does the Seedream 5.0 Pro API cost?

Pay as you go, <!-- prices:start line model=seedream-5.0-pro -->$0.0346 an image at 1.5K and $0.0693 at 2K<!-- prices:end -->. The first reference image is included, and each one after it adds <!-- prices:start reference model=seedream-5.0-pro -->$0.0023<!-- prices:end -->.

### How much does the Seedream 5.0 Lite API cost?

Pay as you go, <!-- prices:start line model=seedream-5.0-lite -->$0.0269 an image at 2K or 4K<!-- prices:end -->: 4K costs what 2K does. Up to 6 reference images are included.

### How much does the Seedream 4.5 API cost?

Pay as you go, <!-- prices:start line model=seedream-4.5 -->$0.0308 an image at 2K or 4K<!-- prices:end -->, up to 6 reference images included.

### What is the cheapest Seedream API?

Of the five models, Seedream 5.0 Flash costs the least per image: <!-- prices:start line model=seedream-5.0-flash -->$0.0138 an image at 1.5K or 2K<!-- prices:end --> pay as you go, or <!-- prices:start rate model=seedream-5.0-flash size=2K tier=volume_20k -->$0.0127<!-- prices:end --> from $5,000 of top-ups in 30 days, reference images included.

### How much below the official price is it?

Pay as you go is <!-- prices:start below model=seedream-5.5 -->23%<!-- prices:end --> below it, <!-- prices:start below model=seedream-5.5 tier=volume_5k -->26%<!-- prices:end --> from $1,000 of top-ups in 30 days and <!-- prices:start below model=seedream-5.5 tier=volume_20k -->29%<!-- prices:end --> from $5,000, on all five models. Both prices side by side: [the price table](#seedream-api-price-per-image).

### Seedream 5.5 or 5.0 Pro: which costs less?

At 2K, Seedream 5.5: <!-- prices:start rate model=seedream-5.5 size=2K -->$0.0269<!-- prices:end --> an image, against <!-- prices:start rate model=seedream-5.0-pro size=2K -->$0.0693<!-- prices:end --> on 5.0 Pro. At 1.5K it turns from 5 reference images on, because 5.0 Pro charges less for each one: <!-- prices:start each model=seedream-5.0-pro size=1.5K references=5 -->$0.0438<!-- prices:end --> against <!-- prices:start each model=seedream-5.5 size=1.5K references=5 -->$0.0459<!-- prices:end -->.

### What does $10 buy?

At 2K, <!-- prices:start per model=seedream-5.0-flash size=2K usd=10 -->724<!-- prices:end --> images on Seedream 5.0 Flash, <!-- prices:start per model=seedream-5.5 size=2K usd=10 -->371<!-- prices:end --> on 5.5 or <!-- prices:start per model=seedream-5.0-pro size=2K usd=10 -->144<!-- prices:end --> on 5.0 Pro. $10 is the smallest top-up.

### How do I get a Seedream API key?

Sign in at [loopling.ai](https://loopling.ai/developers/keys) with Google or an emailed link, make one top-up, and create a key. No waitlist and no contract. Then send `"model": "seedream-5.5"` to `POST /v1/images/generations`.

### Do I need a Chinese phone number or account?

No. You sign in with Google or with a link we email you, and sign-up isn't limited by country.

### Can Seedream edit my own photos?

Yes. Send up to 10 images in `reference_images`, or 6 on Seedream 5.0 Lite and 4.5, and say in the prompt what to change, naming each by its place: [Edit and combine images, in Python](#edit-and-combine-images-in-python).

### How do I call Seedream from Python?

POST the request to `/v1/images/generations` and poll the `img_…` id it returns until `status` reads `succeeded`, then download `image.url`. The [Python quickstart](#python) is the whole script, on the standard library alone.

### Can I use the OpenAI SDK with Seedream?

Yes. Change the address, the key and the model. The finished image comes back in the answer:

```python
import base64
import os

from openai import OpenAI

client = OpenAI(base_url="https://loopling.ai/v1", api_key=os.environ["LOOPLING_API_KEY"])
result = client.images.generate(
    model="seedream-5.5",
    prompt="A quiet greenhouse at dawn, transparent watercolor",
    size="2048x2048",
)
with open(f"greenhouse.{result.output_format}", "wb") as file:
    file.write(base64.b64decode(result.data[0].b64_json))
```

As pasted: one image at 2K, <!-- prices:start rate model=seedream-5.5 size=2K -->$0.0269<!-- prices:end -->. `client.images.edit` works from your own images. What it reads and what it refuses: [In apps made for OpenAI's images](https://loopling.ai/developers/docs/images#sec-openai).

### How long are images kept?

Until you delete them. `image.url` is valid for 7 days: read the generation again for a fresh link, or call `GET /v1/images/generations/{id}/content`.

## What you don't pay for

- A failed image. It reads `failed`, and the price held when you submitted comes back in full.
- The prompt.
- A deposit or a processing fee.
- Credit that expires. Yours doesn't.

Images are kept until you delete them.

## Same key, other models

Google's Nano Banana 3 makes and edits images on the same endpoint, from up to 14 of yours: <!-- prices:start line model=nano-banana-3 -->$0.0258 an image at 1K and $0.0388 at 2K<!-- prices:end -->. Its code: [nano-banana-3-api](https://github.com/loopling-ai/nano-banana-3-api).

Video, on the same key:

<!-- prices:start siblings self=none -->
| Model | `model` | From, per second | Length | Code |
| --- | --- | ---: | --- | --- |
| PixVerse V7 | `pixverse-v7` | $0.0273 at 480p | 4–60 s | [pixverse-v7-api](https://github.com/loopling-ai/pixverse-v7-api) |
| Gemini Omni 1.2 Flash | `omni-1.2-flash` | $0.0535 at 720p | 3–15 s | [Model page](https://loopling.ai/developers/models/omni-1.2-flash) |
| Seedance 2.6 | `seedance-2.6` | $0.1945 at 720p | 4–30 s | [seedance-2.6-api](https://github.com/loopling-ai/seedance-2.6-api) |
| Seedance 2.6 Flash | `seedance-2.6-flash` | $0.0384 at 480p | 4–30 s | [seedance-2.6-api](https://github.com/loopling-ai/seedance-2.6-api) |
| Muse Video 2 | `muse-video-2` | $0.0616 at 720p | 4–30 s | [muse-video-2-api](https://github.com/loopling-ai/muse-video-2-api) |
| Kling 4.5 | `kling-4.5` | $0.0377 at 480p | 3–45 s | [kling-4.5-api](https://github.com/loopling-ai/kling-4.5-api) |
| Kling 4.0 | `kling-4.0` | $0.1208 at 720p | 4–30 s | [kling-4.0-api](https://github.com/loopling-ai/kling-4.0-api) |
| Seedance 2.0 Mini | `seedance-2.0-mini` | $0.0270 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |
| HappyWan | `happywan` | $0.0385 at 480p | 2–45 s | [happywan-api](https://github.com/loopling-ai/happywan-api) |
| MAGI-2 | `magi-2` | $0.0616 at 1080p | 4–30 s | [magi-2-api](https://github.com/loopling-ai/magi-2-api) |
| Seedance 2.5 Flash | `seedance-2.5-flash` | $0.0517 at 480p | 4–30 s | [seedance-2.5-api](https://github.com/loopling-ai/seedance-2.5-api) |
| Seedance 2.5 | `seedance-2.5` | $0.0791 at 480p | 4–30 s | [seedance-2.5-api](https://github.com/loopling-ai/seedance-2.5-api) |
| Seedance 2.0 | `seedance-2.0` | $0.0541 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |
| Seedance 2.0 Fast | `seedance-2.0-fast` | $0.0433 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |

All of them as ComfyUI nodes: [comfyui-loopling-video](https://github.com/loopling-ai/comfyui-loopling-video). The finished film from your script or a brief, on the same key: [loopling 1.1](https://github.com/loopling-ai/ai-film-generator-api). From [`/v1/models`](https://loopling.ai/v1/models), read on December 26, 2026.
<!-- prices:end -->

---

loopling is an independent API provider, not affiliated with the models' makers.
