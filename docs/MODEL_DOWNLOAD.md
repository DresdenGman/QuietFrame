# Model downloads (legacy)

The current demo does not download or load any weight files. `python main.py` runs from structured observations only. `model/` is an empty placeholder (`model/.gitkeep`).

The optional laptop camera path uses a separate YOLOX file, and its default detector needs no weights. `python -m quietframe.live --synthetic` does not load either bundle.

```bash
python scripts/download_vision_weights.py --accept-license
```

The laptop path is described in [DEMO.md](DEMO.md) and [ROADMAP.md](ROADMAP.md).
