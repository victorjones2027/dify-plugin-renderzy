"""Renderzy Dify Tool Provider — credential validation via GET /api/v1/me (stdlib urllib)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any, Dict

try:
    from dify_plugin import ToolProvider  # type: ignore
    from dify_plugin.errors.tool import ToolProviderCredentialValidationError  # type: ignore
except ImportError:
    class ToolProvider:  # fallback for offline unit testing
        pass

    class ToolProviderCredentialValidationError(ValueError):
        pass


class RenderzyProvider(ToolProvider):
    def _validate_credentials(self, credentials: Dict[str, Any]) -> None:
        api_key = str(credentials.get("api_key") or "").strip()
        base_url = str(credentials.get("base_url") or "https://renderzy.com").rstrip("/")
        if not api_key:
            raise ToolProviderCredentialValidationError(
                "Missing Renderzy API key. Create one at https://renderzy.com/account/#api-keys"
            )
        req = urllib.request.Request(
            f"{base_url}/api/v1/me",
            headers={
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "dify-plugin-renderzy/0.1.0",
            },
            method="GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if "credits" not in data:
                    raise ToolProviderCredentialValidationError("Unexpected response from Renderzy /api/v1/me.")
        except urllib.error.HTTPError as exc:
            raise ToolProviderCredentialValidationError(
                f"Invalid Renderzy API key (HTTP {exc.code}). Check https://renderzy.com/account/#api-keys."
            ) from exc
        except Exception as exc:
            raise ToolProviderCredentialValidationError(f"Unable to reach Renderzy API: {exc}") from exc
