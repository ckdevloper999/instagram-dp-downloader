import os
import re
from io import BytesIO
from urllib.parse import urlparse

import httpx
import instaloader
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import StreamingResponse

app = FastAPI(
    title="API BY CNX — Instagram Profile & DP API",
    description="Look up publicly accessible Instagram profile information and profile pictures.",
    version="1.1.0",
)

USERNAME_RE = re.compile(r"^[A-Za-z0-9._]{1,30}$")
LOADER = instaloader.Instaloader(
    quiet=True,
    download_pictures=False,
    download_videos=False,
    download_video_thumbnails=False,
    save_metadata=False,
    compress_json=False,
)

# Optional: set your own Instagram session cookie in Render Environment.
# Never hardcode or commit a session cookie. It is equivalent to a password.
SESSION_ID = os.getenv("INSTAGRAM_SESSIONID", "").strip()
if SESSION_ID:
    LOADER.context._session.cookies.set(
        "sessionid", SESSION_ID, domain=".instagram.com", path="/"
    )
    LOADER.context._session.headers.update(
        {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"}
    )

def normalize_username(username: str) -> str:
    username = username.strip().lstrip("@")
    if not USERNAME_RE.fullmatch(username):
        raise HTTPException(status_code=400, detail="Invalid Instagram username.")
    return username

def get_profile(username: str):
    username = normalize_username(username)
    try:
        return instaloader.Profile.from_username(LOADER.context, username)
    except instaloader.exceptions.ProfileNotExistsException:
        raise HTTPException(status_code=404, detail="Instagram profile was not found.")
    except instaloader.exceptions.PrivateProfileNotFollowedException:
        raise HTTPException(status_code=403, detail="This profile is private or unavailable to the connected Instagram session.")
    except instaloader.exceptions.LoginRequiredException:
        raise HTTPException(
            status_code=503,
            detail="Instagram requires a valid logged-in session for this lookup. Add your own INSTAGRAM_SESSIONID as a Render environment variable, or try again later. Never share your session cookie publicly.",
        )
    except instaloader.exceptions.TooManyRequestsException:
        raise HTTPException(
            status_code=429,
            detail="Instagram rate-limited this service. Wait before retrying; repeated requests may extend the restriction.",
        )
    except instaloader.exceptions.InstaloaderException as exc:
        # Do not expose request headers, cookies, or other internal session data.
        message = str(exc).lower()
        if "login" in message or "401" in message or "403" in message:
            detail = "Instagram denied this unauthenticated lookup. Configure a valid INSTAGRAM_SESSIONID in Render or retry later."
        elif "429" in message or "too many" in message:
            detail = "Instagram rate-limited this service. Wait before retrying."
        else:
            detail = "Instagram's upstream profile lookup failed. This is an Instagram access restriction or upstream error, not a username-format error."
        raise HTTPException(status_code=503, detail=detail)
    except Exception:
        raise HTTPException(status_code=502, detail="Unable to retrieve this profile right now.")

@app.get("/", tags=["Info"])
def root():
    return {
        "name": "API BY CNX — Instagram Profile & DP API",
        "status": "online",
        "version": app.version,
        "endpoints": {
            "profile": "/api/profile?username=instagram",
            "profile_picture": "/api/dp?username=instagram",
            "download": "/api/dp/download?username=instagram",
            "health": "/health",
            "docs": "/docs",
        },
        "note": "Instagram may require a valid session and may rate-limit automated lookups.",
    }

@app.get("/health", tags=["Info"])
def health():
    return {"status": "ok"}

@app.get("/api/profile", tags=["Instagram Profile"])
def profile_details(username: str = Query(..., min_length=1, max_length=31)):
    profile = get_profile(username)
    return {
        "success": True,
        "username": profile.username,
        "full_name": profile.full_name,
        "biography": profile.biography,
        "profile_pic_url": profile.profile_pic_url,
        "is_private": profile.is_private,
        "is_verified": profile.is_verified,
        "is_business_account": profile.is_business_account,
        "business_category": profile.business_category_name or None,
        "external_url": profile.external_url or None,
        "followers": profile.followers,
        "following": profile.followees,
        "posts": profile.mediacount,
        "user_id": profile.userid,
    }

@app.get("/api/dp", tags=["Instagram DP"])
def profile_picture(username: str = Query(..., min_length=1, max_length=31)):
    profile = get_profile(username)
    return {
        "success": True,
        "username": profile.username,
        "full_name": profile.full_name,
        "is_private": profile.is_private,
        "profile_pic_url": profile.profile_pic_url,
    }

@app.get("/api/dp/download", tags=["Instagram DP"])
def download_profile_picture(username: str = Query(..., min_length=1, max_length=31)):
    profile = get_profile(username)
    image_url = profile.profile_pic_url
    parsed = urlparse(image_url)
    if parsed.scheme != "https" or not parsed.hostname or not (
        parsed.hostname == "instagram.com"
        or parsed.hostname.endswith(".cdninstagram.com")
        or parsed.hostname.endswith(".fbcdn.net")
    ):
        raise HTTPException(status_code=502, detail="Instagram returned an unexpected image URL.")
    try:
        response = httpx.get(
            image_url,
            follow_redirects=True,
            timeout=20.0,
            headers={"User-Agent": "Mozilla/5.0"},
        )
        response.raise_for_status()
        final_host = response.url.host
        if not (
            final_host == "instagram.com"
            or final_host.endswith(".cdninstagram.com")
            or final_host.endswith(".fbcdn.net")
        ):
            raise HTTPException(status_code=502, detail="Instagram redirected to an unexpected image host.")
        content_type = response.headers.get("content-type", "")
        if not content_type.startswith("image/"):
            raise HTTPException(status_code=502, detail="The profile image could not be downloaded.")
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Failed to fetch the profile image from Instagram.")
    extension = "jpg" if "jpeg" in content_type else content_type.split("/")[-1].split(";")[0]
    return StreamingResponse(
        BytesIO(response.content),
        media_type=content_type,
        headers={"Content-Disposition": f'attachment; filename="{profile.username}-dp.{extension}"'},
    )
