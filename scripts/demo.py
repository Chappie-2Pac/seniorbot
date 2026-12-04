#!/usr/bin/env python3
"""Run the deterministic Seniorbot text pipeline with in-process doubles."""

from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from seniorbot.contracts import AdapterBase, LLMResponse, TTSResult
from seniorbot.pipeline import VoicePipeline


class DemoLLM(AdapterBase):
    def __init__(self) -> None:
        self.calls = 0

    def generate(self, request):
        self.calls += 1
        return LLMResponse("The local pipeline is ready.", tokens=6)

    def stream_chunks(self, request):
        yield from ()


class DemoTTS(AdapterBase):
    def __init__(self) -> None:
        self.outputs: list[str] = []

    def synthesize(self, text: str) -> TTSResult:
        self.outputs.append(text)
        return TTSResult(audio_path="demo://audio-output")


def main() -> int:
    llm = DemoLLM()
    tts = DemoTTS()
    pipeline = VoicePipeline(asr=AdapterBase(), llm=llm, tts=tts)
    statuses = pipeline.start()
    normal_turn = pipeline.handle_text("Summarize the system status.", route_hint="fast")
    urgent_turn = pipeline.handle_text("This is an emergency")

    passed = (
        all(status.ready for status in statuses)
        and normal_turn.route == "fast"
        and normal_turn.response_text == "The local pipeline is ready."
        and urgent_turn.route == "policy"
        and llm.calls == 1
        and len(tts.outputs) == 2
    )
    receipt = {
        "demo": "seniorbot-offline-pipeline",
        "status": "PASS" if passed else "FAIL",
        "adapter_statuses": [status.name for status in statuses],
        "normal_route": normal_turn.route,
        "normal_response": normal_turn.response_text,
        "urgent_route": urgent_turn.route,
        "llm_calls": llm.calls,
        "tts_outputs": len(tts.outputs),
    }
    print(json.dumps(receipt, ensure_ascii=False, sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
