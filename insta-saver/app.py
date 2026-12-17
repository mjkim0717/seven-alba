"""인스타 세이버: 공개 인스타그램 게시물(사진·영상·여러 장)을 저장하는 작은 서버."""
import os
import re
from urllib.parse import urlparse

import requests
from flask import Flask, Response, abort, jsonify, request, send_from_directory
from gallery_dl import config as gdl_config
from gallery_dl import job as gdl_job

app = Flask(__name__, static_folder="static")

# 로그인해야 보이는 게시물이 많아서, 쿠키 파일(Netscape 형식)이 있으면 씁니다.
COOKIES = os.environ.get("IG_COOKIES_FILE")
gdl_config.clear()
if COOKIES and os.path.exists(COOKIES):
    gdl_config.set(("extractor", "instagram"), "cookies", COOKIES)
gdl_config.set(("extractor", "instagram"), "videos", True)

POST_RE = re.compile(
    r"^https?://(www\.)?instagram\.com/(?:[\w.]+/)?(p|reel|reels|tv)/[\w-]+/?", re.I
)
CDN_SUFFIXES = (".cdninstagram.com", ".fbcdn.net")
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)


def collect(url):
    """gallery-dl로 게시물 안의 미디어 목록을 가져옵니다."""
    j = gdl_job.DataJob(url, file=None)
    j.run()
    items, error = [], None
    for msg in j.data:
        if msg[0] == -1:
            error = msg[1].get("message") or msg[1].get("error")
        elif msg[0] == 3:  # Message.Url
            media_url, meta = msg[1], msg[2]
            ext = (meta.get("extension") or "jpg").lower()
            is_video = ext in ("mp4", "mov", "webm") or bool(meta.get("video_url"))
            items.append({
                "url": media_url,
                "type": "video" if is_video else "image",
                "ext": ext,
                "thumb": meta.get("display_url") or (None if is_video else media_url),
                "name": "{}_{}_{}.{}".format(
                    meta.get("username") or "instagram",
                    meta.get("post_shortcode") or meta.get("shortcode") or "post",
                    meta.get("num") or len(items) + 1,
                    ext,
                ),
                "user": meta.get("username"),
                "caption": (meta.get("description") or "")[:300],
            })
    return items, error


def is_cdn(u):
    p = urlparse(u)
    host = (p.hostname or "").lower()
    return p.scheme == "https" and host.endswith(CDN_SUFFIXES)


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.post("/api/info")
def info():
    url = ((request.get_json(silent=True) or {}).get("url") or "").strip()
    m = POST_RE.match(url)
    if not m:
        return jsonify(error="인스타그램 게시물·릴스 주소를 넣어 주세요. 예: https://www.instagram.com/p/XXXX/"), 400
    clean = m.group(0)
    try:
        items, error = collect(clean)
    except Exception as exc:  # noqa: BLE001
        items, error = [], str(exc)
    if not items:
        hint = "비공개 계정이거나, 인스타그램이 로그인을 요구하고 있어요."
        if not COOKIES:
            hint += " 서버에 쿠키 파일(IG_COOKIES_FILE)을 넣으면 해결되는 경우가 많아요."
        return jsonify(error=hint, detail=error), 422
    return jsonify(items=items)


@app.get("/api/media")
def media():
    """인스타 CDN 파일을 대신 받아 전달합니다(미리보기·다운로드용). CDN 주소만 허용."""
    u = request.args.get("u", "")
    if not is_cdn(u):
        abort(400)
    name = re.sub(r"[^\w.\-]", "_", request.args.get("name", "instagram"))[:120]
    upstream = requests.get(u, stream=True, timeout=30, headers={"User-Agent": UA})
    if upstream.status_code != 200:
        abort(502)
    headers = {
        "Content-Type": upstream.headers.get("Content-Type", "application/octet-stream"),
        "Cache-Control": "private, max-age=3600",
    }
    if upstream.headers.get("Content-Length"):
        headers["Content-Length"] = upstream.headers["Content-Length"]
    if request.args.get("dl"):
        headers["Content-Disposition"] = f'attachment; filename="{name}"'
    return Response(upstream.iter_content(64 * 1024), headers=headers)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)), debug=False)
