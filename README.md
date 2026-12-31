# dify-plugin-renderzy

[![Official Dify Marketplace](https://img.shields.io/badge/Dify%20Marketplace-Merged%20%234623-2563EB?style=flat-square)](https://github.com/langgenius/dify-plugins/pull/4623)

Official Dify Tool Plugin (merged into [`langgenius/dify-plugins`](https://github.com/langgenius/dify-plugins/pull/4623)) for pay-per-clip AI video (**MiniMax H3 480P-lite/768P/2K**, **HappyWan 48 kHz native audio**, **Wan 3.0 US/EU**) and image generation (**Seedream 5.5 native transparent RGBA PNG**, **Qwen Image 2.1/3.0**, **MiniMax H3 Image**) powered by [Renderzy REST API v1](https://renderzy.com/docs/).

One-time non-expiring credits start at **[$3.99 Trial = 11 MiniMax H3 480P-lite clips](https://renderzy.com/pricing/#trial)** (no monthly subscription, **100% automatic refund on failed renders**, **7-day full refund on unused packs**).

## Included Tools (`v0.2.0`)
- `generate_video`: Async submit + bounded poll + `refunded` auto-refund flag + 12h MP4 download URL; supports **`480P-lite` (3 cr/5s)**, **Start/End Frames (`first_frame_url`, `last_frame_url`)**, **up to 5 `reference_image_urls`**, and **`negative_prompt`** (HappyWan / Wan 3.0).
- `generate_image`: Synchronous 1-credit image generation (`seedream-5-5`, `qwen-image-2-1`, `minimax-h3-image`) with **multi-reference I2I editing** (`reference_image_urls`), **`negative_prompt`** (Qwen Image), and native transparent RGBA PNG (`seedream-5-5`).
- `check_balance`: Read remaining paid and free bonus credits via `GET /api/v1/me`.

## Setup
1. Install **`Renderzy AI Video & Image`** directly from the **Dify Plugin Marketplace** (merged via [`langgenius/dify-plugins#4623`](https://github.com/langgenius/dify-plugins/pull/4623)), or package locally with `dify plugin package ./`.
2. Create a Bearer API key at [renderzy.com/account/#api-keys](https://renderzy.com/account/#api-keys).
3. Prefer Dify Custom Tools (OpenAPI 3.1)? Import directly from `https://github.com/victorjones2027/renderzy-api-examples/tree/main/examples/dify-custom-gpt`.

## Tests (Zero External Dependencies Required)
```bash
python -m unittest discover -s tests -v
```

## Privacy & License
See [`PRIVACY.md`](PRIVACY.md) and MIT [`LICENSE`](LICENSE).
