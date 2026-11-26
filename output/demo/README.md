# EstateAI RAG demo

85-second silent screen recording with English captions. The application UI and sample documents remain in French.

Watch the [public YouTube demo](https://youtu.be/GeeIf2HMI60). Source code: [agigox/estate-ai](https://github.com/agigox/estate-ai).

Raw recordings, logs and review frames are local generated files, excluded from Git.

## Files

- `estateai-rag-demo.mp4`: final shareable H.264 video with visible English captions.
- `captions.en.srt`: optional separate English subtitle track.
- `estateai-rag-demo-raw.webm`: source recording, with the same caption overlays.
- `record-rag-demo.js`: reproducible browser sequence, using real API requests.
- `recording-log.txt`: captured answer and abstention evidence.

## Story

- 00:00–00:12: product homepage and selected-document assistant.
- 00:12–00:42: Versailles bedroom question; two bedrooms and filename/page evidence.
- 00:42–01:08: Sartrouville construction year; explicit missing-information answer.
- 01:08–01:25: source-verification reminder and fictional-data/local-prototype scope.

The recording does not mock network responses or replace generated text. Only presentation overlays and temporary hiding of the development toolbar are used. Captions are editorial explanations, not application features. No microphone or audio track is recorded.

## Reproduce

Start the existing local frontend on 3003, FastAPI on 8000 and Ollama on 11434 using the milestone setup. Then, from the repository root:

```bash
playwright-cli -s=rag-demo open --browser=chrome --headed http://127.0.0.1:3003/
playwright-cli -s=rag-demo run-code --filename=output/demo/record-rag-demo.js
playwright-cli -s=rag-demo close
sh output/demo/render-demo.sh
```

The script expects the local repository path used in this workspace; adjust its recording destination on another machine. The model and machine speed may change timing or wording. Review all answers and captions before sharing a new recording.

## Verification

Verified 2026-11-26: 85.000 seconds, H.264, 1440 × 1000, 3,377,754 bytes, no audio stream. Full decode completed without errors. Five frames covering introduction, answer, evidence, abstention and conclusion were visually reviewed. Raw capture is approximately two minutes; only pauses are shortened, with normal playback speed and no replacement of responses.
