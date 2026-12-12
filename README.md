Instagram DP Downloader API by CNX

A lightweight Instagram Profile Picture Downloader API built with Python and FastAPI.

API BY CNX | Version 1.0.0

Features

- Download publicly accessible Instagram profile pictures.
- Retrieve HD profile picture URLs when available.
- Get public profile information.
- Fast JSON API responses.
- Swagger API documentation.
- Health-check endpoint.
- Input validation and error handling.
- Ready for Render deployment.

Technology

- Python 3
- FastAPI
- Uvicorn
- Requests

Installation

git clone YOUR_REPOSITORY_URL
cd instagram-dp-downloader
pip install -r requirements.txt

Run Locally

uvicorn main:app --host 0.0.0.0 --port 8000

API Endpoints

1. Home

GET /

2. Health Check

GET /health

3. Instagram DP Downloader

GET /api/dp?username=instagram

Example Request

curl "http://localhost:8000/api/dp?username=instagram"

Example JSON Response

{
  "success": true,
  "developer": "CNX",
  "username": "instagram",
  "profile_pic_url": "https://example.com/profile.jpg"
}

Response fields depend on publicly available Instagram profile data.

API Documentation

After starting the API, visit:

- Swagger UI: "/docs"
- ReDoc: "/redoc"

Render Deployment

1. Upload the source code to GitHub.
2. Open Render Dashboard.
3. Create a new Web Service.
4. Connect your GitHub repository.
5. Select Python runtime.

Build Command:

pip install -r requirements.txt

Start Command:

uvicorn main:app --host 0.0.0.0 --port $PORT

Project Structure

instagram-dp-downloader/
├── main.py
├── requirements.txt
├── README.md
└── render.yaml

Developer

API BY CNX

Built with Python and FastAPI.

Disclaimer

This API is intended for publicly accessible profile information and legitimate use. Respect Instagram's terms, privacy settings, and applicable laws. It does not bypass private-account restrictions.
