# API BY CNX — Instagram Profile & DP API

FastAPI service for looking up information exposed by publicly accessible Instagram profiles.

## Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | Health check |
| GET | `/api/profile?username=instagram` | Profile details |
| GET | `/api/dp?username=instagram` | Profile picture URL |
| GET | `/api/dp/download?username=instagram` | Download profile picture |
| GET | `/docs` | Swagger API documentation |
| GET | `/redoc` | ReDoc documentation |

## Profile details endpoint

Request:

```http
GET /api/profile?username=instagram
```

Example response shape (actual values depend on the profile and what Instagram exposes):

```json
{
  "success": true,
  "username": "instagram",
  "full_name": "Instagram",
  "biography": "Example profile biography",
  "profile_pic_url": "https://...",
  "is_private": false,
  "is_verified": true,
  "is_business_account": false,
  "business_category": null,
  "external_url": "https://...",
  "followers": 0,
  "following": 0,
  "posts": 0,
  "user_id": 0
}
```

The zeroes and example text above only illustrate the response format; they are not live profile data.

## Instagram access and rate limits

Instagram frequently restricts automated profile lookups. An unauthenticated request may fail with a login-required, 403, or rate-limit response. The API cannot guarantee availability simply by being deployed.

An optional session cookie can be configured using your own Instagram account:

1. In Render, open the service's **Environment** settings.
2. Add `INSTAGRAM_SESSIONID` with your own valid Instagram session cookie.
3. Save changes and redeploy.

Treat this cookie like a password. Never paste it into chat, commit it to GitHub, expose it in a frontend, or share it. Use an account you control, follow Instagram's terms, and remove the variable if you no longer need it. A session cookie does not guarantee access and Instagram can still block or rate-limit requests.

## Deploy on Render

The repository includes `render.yaml`. Create a Blueprint in Render and connect this repository.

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

- Private profiles are not bypassed.
- Follower, following, post counts, bio, and other fields are returned only when Instagram makes them available to the connected session.
- Instagram can change its internal endpoints and restrict automated access without notice.
- Profile-picture URLs can expire or change.
- This independent project is not affiliated with Instagram or Meta. Use profile data and images only in ways permitted by applicable law and Instagram's terms.

## Project files

- `main.py` — FastAPI application
- `requirements.txt` — Python dependencies
- `render.yaml` — Render deployment configuration
- `README.md` — Documentation

## License

MIT
