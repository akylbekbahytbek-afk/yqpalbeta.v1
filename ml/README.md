# ML Folder (Current)

This project currently uses prebuilt model artifacts directly:

- `yqralai_models_v1.pkl`
- `yqralai_model_info.json`

Backend AI loader reads these files at runtime for `POST /predictions`.

Current canonical runtime flow uses:
- `POST /api/v1/model-predictions`
- `GET /api/v1/model-predictions`
- `GET /api/v1/model-predictions/{id}`

The legacy `POST /api/v1/predictions` endpoint remains deprecated compatibility
flow only.

No local training pipeline is required for current MVP runtime.
