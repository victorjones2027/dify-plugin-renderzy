# dify-plugin-renderzy

Dify Tool Plugin for pay-per-clip AI video (**MiniMax H3**, **HappyWan 48 kHz native audio**, **Wan 3.0 US/EU**) and image generation (**Seedream 5.5**, **Qwen Image 2.1/3.0**, **MiniMax H3 Image**) powered by [Renderzy REST API v1](https://renderzy.com/docs/).

One-time non-expiring credits start at **[$3.99 Trial = 7 MiniMax H3 clips](https://renderzy.com/pricing/#trial)** (no monthly subscription, **100% automatic refund on failed renders**, **7-day full refund on unused packs**).

## Included Tools
- `generate_video`: Async submit + bounded poll + `refunded` auto-refund flag + 12h MP4 download URL.
- `generate_image`: Synchronous 1-credit image generation (`seedream-5-5`, `qwen-image-2-1`, `minimax-h3-image`).
- `check_balance`: Read remaining paid and free bonus credits via `GET /api/v1/me`.

## Setup
1. Create a Bearer API key at [renderzy.com/account/#api-keys](https://renderzy.com/account/#api-keys).
2. Package with Dify Plugin CLI (`dify plugin package ./`) or import our OpenAPI 3.1 schema directly via Dify Custom Tools: `https://github.com/victorjones2027/renderzy-api-examples/tree/main/examples/dify-custom-gpt`.

## Tests (Zero External Dependencies Required)
```bash
python -m unittest discover -s tests -v
```

## Privacy & License
See [`PRIVACY.md`](PRIVACY.md) and MIT [`LICENSE`](LICENSE).
