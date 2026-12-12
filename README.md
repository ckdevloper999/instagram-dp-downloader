# API BY CNX — Instagram DP Downloader

A FastAPI service that looks up profile pictures from publicly accessible Instagram profiles.

## Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | Health check |
| GET | `/api/dp?username=instagram` | Profile details and profile picture URL |
| GET | `/api/dp/download?username=instagram` | Download the profile picture |
| GET | `/docs` | Interactive Swagger documentation |
| GET | `/redoc` | ReDoc documentation |

Example:

```bash
curl "https://YOUR-SERVICE.onrender.com/api/dp?username=instagram"
curl -L "https://YOUR-SERVICE.onrender.com/api/dp/download?username=instagram" -o instagram-dp.jpg
```

## Deploy on Render

This repository includes `render.yaml`. In Render, create a new Blueprint and connect this repository.

Manual Web Service settings:
- Runtime: Python
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Health check path: `/health`

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000/docs`.

## Limitations

- Publicly accessible profiles only. Private-account restrictions are not bypassed.
- Instagram may rate-limit or block automated lookups. A successful deployment does not guarantee uninterrupted availability.
- The API returns the profile-picture URL exposed by the upstream library; it does not upscale or create image detail.
- Use downloaded images only where you have permission and comply with Instagram's terms and applicable law.
- This is an independent project and is not affiliated with Instagram or Meta.

## Project files

- `main.py` — FastAPI application
- `requirements.txt` — Python dependencies
- `render.yaml` — Render deployment configuration
- `README.md` — Documentation

## License

MIT
