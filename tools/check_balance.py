"""Dify Tool: Check Renderzy Credit Balance (stdlib urllib)."""

from __future__ import annotations

from collections.abc import Generator
from typing import Any, Dict

from tools.generate_video import Tool, ToolInvokeMessage, _api_json


class CheckBalanceTool(Tool):
    def _invoke(self, tool_parameters: Dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        creds = self.runtime.credentials
        api_key = str(creds.get("api_key") or "").strip()
        base = str(creds.get("base_url") or "https://renderzy.com").rstrip("/")
        me = _api_json(f"{base}/api/v1/me", api_key=api_key, method="GET")
        result = {
            "credits": int(me.get("credits", 0)),
            "paid_credits": int(me.get("paidCredits", 0)),
            "bonus_credits": int(me.get("bonusCredits", 0)),
        }
        yield self.create_json_message(result)
        yield self.create_text_message(
            f"Renderzy balance: {result['paid_credits']} paid credits + {result['bonus_credits']} free bonus credits."
        )
