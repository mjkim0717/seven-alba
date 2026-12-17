# 인스타 세이버

공개 인스타그램 게시물·릴스 주소를 넣으면 사진과 영상(여러 장 게시물 포함)을 원본으로 저장하는 웹사이트.

## 실행

```bash
pip install -r requirements.txt
python app.py            # http://localhost:8000
```

또는 Docker: `docker build -t insta-saver . && docker run -p 8000:8000 insta-saver`

## 구조
- `app.py` — Flask 서버. `gallery-dl`로 게시물의 미디어 목록을 뽑고(`/api/info`),
  인스타 CDN 파일을 대신 받아 전달합니다(`/api/media`, CDN 주소만 허용).
- `static/index.html` — 화면 (주소 입력 → 미리보기 → 개별/전체 저장)

## 로그인 요구 시
인스타그램은 로그인 안 한 요청을 자주 막습니다. 브라우저에서 인스타에 로그인한 뒤
쿠키를 Netscape 형식(cookies.txt)으로 내보내고 `IG_COOKIES_FILE=/경로/cookies.txt`로 지정하세요.
부계정 사용을 권장합니다(차단 위험).

## 주의
본인 게시물이나 허락받은 콘텐츠만 저장하세요. 인스타그램 이용약관은 자동 수집을 제한합니다.
