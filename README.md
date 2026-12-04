# Seniorbot

[![CI](https://github.com/Chappie-2Pac/seniorbot/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Chappie-2Pac/seniorbot/actions/workflows/ci.yml)

## A deterministic voice-assistant core for local edge AI

Seniorbot is a hardware-agnostic Python core for voice assistants that combine
automatic speech recognition, dialogue state, local language models, text-to-
speech, bounded memory, and explicit safety policy.

The project demonstrates how I design an AI product as a set of replaceable,
testable contracts instead of one tightly coupled hardware application.

The [Seniorbot portfolio case study](https://werkstatt-core.ludwig-grosse484994.chatgpt.site/en/seniorbot)
shows the wider local edge-AI integration story and the runtime evidence around
this public core.

## Architecture

```mermaid
flowchart LR
    I[Audio or text input] --> A[ASR adapter]
    A --> P[Policy + bounded dialogue]
    P --> R[Fast/full LLM routing]
    R --> M[Explicit memory context]
    M --> T[TTS adapter]
    T --> O[Audio output]
    P -. safety override .-> T
    R -. replaceable protocol .-> X[Local model or test double]
```

The pipeline is implemented in `seniorbot/pipeline.py`. ASR, LLM, and TTS
integrations are defined by protocols in `seniorbot/adapters.py`; the core can
therefore be tested with in-process doubles and connected to real hardware or
model services at the integration boundary.

![Seniorbot pipeline verification](docs/assets/seniorbot-pipeline-proof.svg)

<sub>Illustrative transcript based on a real local run: the text suite passes and the same pipeline contract runs ASR → dialogue → local LLM → TTS with test doubles.</sub>

### A 60-second engineering read

- **Contracts:** ASR, LLM, TTS, lifecycle, streaming, and readiness are replaceable protocols.
- **Runtime safety:** policy can terminate or prefix a response before model execution.
- **State discipline:** dialogue and memory are bounded, explicit, and testable.
- **Edge readiness:** hardware and model services remain integration concerns, not core assumptions.

## What I built here

- Stable contracts for ASR, LLM, TTS, lifecycle, readiness, and streaming.
- A `VoicePipeline` with explicit text and audio boundaries.
- Bounded dialogue and memory state with conservative retrieval.
- Explicit memory promotion, retrieval, and deletion operations.
- Deterministic fast/full model routing and an in-memory response cache.
- Confidence-gated streaming decisions for incremental ASR results.
- Policy decisions that can terminate or prefix a model response before model
  execution.
- A documented s6-rc service topology contract for readiness, voice processing,
  and online bundle ownership; deployment-specific service scripts remain in
  the target edge image.
- A text-first test suite that validates the system without microphone,
  speaker, model download, network service, or audio recording.

## Quickstart

Python 3.10 or newer is supported.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install '.[test]'
python -m pytest -q -p no:cacheprovider
```

The current suite covers routing, dialogue state, bounded memory, streaming,
policy decisions, and the complete text pipeline.

### Offline demo

For a model-free, hardware-free pipeline proof, run:

```bash
python3 scripts/demo.py
```

The command exercises readiness, fast-route dialogue, policy handling for an
urgent input, and TTS handoff with in-process doubles, then prints one JSON
receipt. It does not download a model, access a microphone, or call a network
service.

Connect concrete adapters through the stable pipeline contract:

```python
from seniorbot.pipeline import VoicePipeline

pipeline = VoicePipeline(asr=asr_adapter, llm=llm_adapter, tts=tts_adapter)
pipeline.start()
turn = pipeline.handle_text("Summarize the latest system status.", route_hint="fast")
print(turn.response_text)
```

## Project layout

| Path | Responsibility |
|---|---|
| `seniorbot/contracts.py` | ASR, LLM, TTS, lifecycle, and streaming contracts |
| `seniorbot/adapters.py` | Replaceable integration protocols |
| `seniorbot/pipeline.py` | End-to-end orchestration from text/audio input to TTS output |
| `seniorbot/dialogue.py` | Bounded conversation state |
| `seniorbot/memory.py` | Explicit STM/MTM/LTM-style memory state and retrieval |
| `seniorbot/routing.py` | Fast/full model routing and response caching |
| `seniorbot/policy.py` | Deterministic safety decisions |
| `services/full-s6/` | Minimal s6-rc lifecycle and dependency contract |
| `tests/` | In-process adapter and pipeline verification |

## Engineering value

Seniorbot is a strong example of edge-AI systems engineering: the model is
replaceable, hardware is isolated behind adapters, state is bounded, and every
important boundary can be tested independently. Device drivers, model
weights, recordings, and deployment configuration belong in the integration
environment, keeping the core portable and reviewable.

## License

MIT. See [`LICENSE`](LICENSE).
