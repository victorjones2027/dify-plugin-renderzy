"""Dify Tool: Generate AI Video via Renderzy REST API v1 (stdlib urllib)."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Generator
from typing import Any, Dict

try:
    from dify_plugin import Tool  # type: ignore
    from dify_plugin.entities.tool import ToolInvokeMessage  # type: ignore
except ImportError:
    class ToolInvokeMessage(dict):
        pass

    class Tool:
        def __init__(self, credentials: Dict[str, Any] | None = None) -> None:
            self.runtime = type("RT", (), {"credentials": credentials or {}})()

        def create_json_message(self, payload: Dict[str, Any]) -> ToolInvokeMessage:
            return ToolInvokeMessage(type="json", message=payload)

        def create_text_message(self, text: str) -> ToolInvokeMessage:
            return ToolInvokeMessage(type="text", message=text)


def _api_json(url: str, api_key: str, method: str = "GET", payload: Dict[str, Any] | None = None) -> Dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "User-Agent": "dify-plugin-renderzy/0.1.0",
    }
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        if exc.code == 402:
            raise RuntimeError(
                "Insufficient Renderzy credits (HTTP 402). Top up one-time non-expiring credits from $3.99 at https://renderzy.com/pricing/#trial."
            ) from exc
        raise RuntimeError(f"Renderzy API HTTP {exc.code}: {body[:200]}") from exc


class GenerateVideoTool(Tool):
    def _invoke(self, tool_parameters: Dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        creds = self.runtime.credentials
        api_key = str(creds.get("api_key") or "").strip()
        base = str(creds.get("base_url") or "https://renderzy.com").rstrip("/")
        model_slug = str(tool_parameters.get("model_slug") or "minimax-h3")
        prompt = str(tool_parameters.get("prompt") or "").strip()
        resolution = str(tool_parameters.get("resolution") or "768P-lite")
        duration = int(tool_parameters.get("duration") or 5)
        ratio = str(tool_parameters.get("ratio") or "16:9")
        poll_sec = float(tool_parameters.get("poll_interval_sec") or 10.0)
        max_polls = int(tool_parameters.get("max_polls") or 24)

        params: Dict[str, Any] = {"resolution": resolution, "duration": duration, "ratio": ratio}
        if model_slug in ("happywan", "wan-3-0"):
            params["audio"] = True
        first_frame = str(tool_parameters.get("first_frame_url") or "").strip()
        last_frame = str(tool_parameters.get("last_frame_url") or "").strip()
        ref_urls_raw = tool_parameters.get("reference_image_urls")
        neg_prompt = str(tool_parameters.get("negative_prompt") or "").strip()
        if ref_urls_raw:
            refs = (
                [str(u).strip() for u in ref_urls_raw if str(u).strip()]
                if isinstance(ref_urls_raw, list)
                else [u.strip() for u in str(ref_urls_raw).split(",") if u.strip()]
            )
            if refs:
                params["referenceImageUrls"] = refs
        else:
            if first_frame:
                params["firstFrameUrl"] = first_frame
            if last_frame:
                params["lastFrameUrl"] = last_frame
        if neg_prompt and model_slug in ("happywan", "wan-3-0"):
            params["negativePrompt"] = neg_prompt

        sub = _api_json(
            f"{base}/api/v1/generate",
            api_key=api_key,
            method="POST",
            payload={"modelSlug": model_slug, "prompt": prompt, "params": params},
        )
        job = sub.get("job") or {}
        job_id = str(job.get("id") or "")
        latest = job
        for _ in range(max_polls):
            if latest.get("status") in ("succeeded", "failed"):
                break
            time.sleep(poll_sec)
            polled = _api_json(f"{base}/api/v1/jobs/{urllib.parse.quote(job_id, safe='')}", api_key=api_key)
            latest = polled.get("job") or latest

        if latest.get("status") == "succeeded":
            dl = latest.get("downloadUrl") or f"{base}/api/v1/media/{job_id}"
            result = {
                "ok": True,
                "job_id": job_id,
                "model_slug": model_slug,
                "status": "succeeded",
                "refunded": False,
                "download_url": f"{dl}?download=1",
            }
            yield self.create_json_message(result)
            yield self.create_text_message(f"Video ready ({job_id}): {result['download_url']} (cached 12 hours).")
            return

        refunded = bool(latest.get("refunded", False))
        err = latest.get("errorMessage") or "Render timed out."
        result = {
            "ok": False,
            "job_id": job_id,
            "status": latest.get("status", "failed"),
            "refunded": refunded,
            "error_message": err,
        }
        yield self.create_json_message(result)
        yield self.create_text_message(f"Renderzy job {job_id} failed (auto_refunded={refunded}): {err}")
