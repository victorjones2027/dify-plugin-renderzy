"""Dify Tool: Generate AI Image via Renderzy REST API v1 (stdlib urllib)."""

from __future__ import annotations

from collections.abc import Generator
from typing import Any, Dict

from tools.generate_video import Tool, ToolInvokeMessage, _api_json


class GenerateImageTool(Tool):
    def _invoke(self, tool_parameters: Dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        creds = self.runtime.credentials
        api_key = str(creds.get("api_key") or "").strip()
        base = str(creds.get("base_url") or "https://renderzy.com").rstrip("/")
        model_slug = str(tool_parameters.get("model_slug") or "seedream-5-5")
        prompt = str(tool_parameters.get("prompt") or "").strip()
        size = str(tool_parameters.get("size") or "1024x1024")
        params = {"aspectRatio": "16:9", "area": "2K"} if model_slug == "minimax-h3-image" else {"size": size}

        res = _api_json(
            f"{base}/api/v1/generate",
            api_key=api_key,
            method="POST",
            payload={"modelSlug": model_slug, "prompt": prompt, "params": params},
        )
        job = res.get("job") or {}
        job_id = str(job.get("id") or "")
        dl = job.get("downloadUrl") or f"{base}/api/v1/media/{job_id}"
        result = {
            "ok": True,
            "job_id": job_id,
            "model_slug": model_slug,
            "download_url": f"{dl}?download=1",
        }
        yield self.create_json_message(result)
        yield self.create_text_message(f"Image ready ({job_id}): {result['download_url']}")
