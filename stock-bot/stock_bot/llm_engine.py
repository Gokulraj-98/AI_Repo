from __future__ import annotations

import json

try:
    from openai import OpenAI
except ModuleNotFoundError:  # optional dependency
    OpenAI = None

from stock_bot.models import BreakoutSignal, TradeDecision


class LLMTradeReasoner:
    def __init__(self, api_key: str, model: str) -> None:
        self.client = OpenAI(api_key=api_key) if (api_key and OpenAI is not None) else None
        self.model = model

    def review_signal(self, signal: BreakoutSignal, estimated_net_pnl: float) -> TradeDecision:
        if not self.client:
            return TradeDecision(
                symbol=signal.symbol,
                action="BUY" if estimated_net_pnl > 0 else "SKIP",
                reason="No LLM key configured; deterministic fallback decision.",
                confidence=0.5,
            )

        prompt = {
            "task": "Evaluate breakout trade with critical + logical reasoning",
            "rules": [
                "Reject trades with negative expected net pnl",
                "Prefer clear trend continuation",
                "Be conservative when confidence is low",
            ],
            "signal": signal.__dict__,
            "estimated_net_pnl": estimated_net_pnl,
            "response_format": {"action": "BUY|SKIP", "reason": "string", "confidence": "0-1"},
        }

        response = self.client.responses.create(
            model=self.model,
            input=[{"role": "user", "content": json.dumps(prompt)}],
        )

        text = response.output_text
        try:
            parsed = json.loads(text)
            return TradeDecision(
                symbol=signal.symbol,
                action=parsed.get("action", "SKIP"),
                reason=parsed.get("reason", "LLM response parsed."),
                confidence=float(parsed.get("confidence", 0.5)),
            )
        except json.JSONDecodeError:
            return TradeDecision(
                symbol=signal.symbol,
                action="SKIP",
                reason=f"Unstructured LLM response: {text[:200]}",
                confidence=0.3,
            )
