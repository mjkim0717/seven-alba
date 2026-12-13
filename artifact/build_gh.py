"""Build the GitHub Pages version (Gemini API) from the claude.ai artifact source.

    python build_gh.py            -> writes ../index.html

The artifact (index.html in this folder) stays the source of truth; run this after changing it.
"""
import io, os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
src = io.open(os.path.join(here, 'index.html'), encoding='utf-8').read()
shim = io.open(os.path.join(here, 'gh_shim.html'), encoding='utf-8').read()
settings = io.open(os.path.join(here, 'gh_settings.html'), encoding='utf-8').read()
s = src

def rep(a, b, count=1):
    global s
    n = s.count(a)
    if n != count:
        sys.exit(f'expected {count} of: {a[:70]!r}, found {n}')
    s = s.replace(a, b)

# claude.ai-only page metadata
s = re.sub(r'\s*<meta name="claude:search"[^>]*>', '', s, count=1)

# settings button in the header, settings dialog before the app script
rep('<span class="n" id="cnt"></span></div>',
    '<span class="n" id="cnt"></span><button id="gear" aria-label="제미나이 설정">⚙</button></div>')
rep('button.danger{', '''header #gear{background:none;color:#fff;font-size:24px;min-height:44px;width:44px;padding:0;margin-left:6px}
dialog.gm{border:0;border-radius:16px;padding:20px;max-width:380px;width:calc(100% - 32px);background:var(--card,#fff);color:var(--ink,#12201c)}
dialog.gm::backdrop{background:rgba(0,0,0,.55)}
dialog.gm h3{margin:0 0 8px;font-size:19px}
dialog.gm p{margin:0 0 10px;font-size:14px;line-height:1.5}
dialog.gm a{color:inherit;font-weight:700}
dialog.gm label{display:grid;gap:4px;margin-bottom:10px;font-size:14px;font-weight:600}
dialog.gm label small{font-weight:400;color:var(--mut)}
dialog.gm input,dialog.gm select{min-height:44px;border:1px solid var(--line);border-radius:8px;padding:0 10px;font-size:16px;background:var(--field);color:var(--ink);width:100%}
dialog.gm .row{display:flex;gap:8px}
dialog.gm .row button{flex:1;min-height:48px}
dialog.gm .ok{background:var(--g);color:var(--lime)}
dialog.gm .gm-msg{min-height:1.5em;font-weight:600}
dialog.gm .gm-note{font-size:12px;color:var(--mut);margin-top:10px}
dialog.gm .wide{width:100%;min-height:44px;margin-top:8px}
dialog.gm .gm-list{margin:0 0 10px;padding-left:18px;font-size:14px;line-height:1.5}
dialog.gm .gm-list li{margin-bottom:4px}
dialog.gm .gm-share{margin-top:12px;border-top:1px solid var(--line);padding-top:10px}
dialog.gm .gm-share summary{font-weight:700;min-height:44px;display:flex;align-items:center;cursor:pointer}
dialog.gm textarea{width:100%;font:12px/1.4 monospace;border:1px solid var(--line);border-radius:8px;padding:8px;background:var(--field);color:var(--ink);word-break:break-all}
button.danger{''')

# records live in this browser here, not in an account
rep("$('note').textContent = why + ' 지금은 이 기기 브라우저에만 저장돼요.';",
    "$('note').textContent = '기록은 이 기기 브라우저에만 저장돼요. 사진은 읽을 때만 제미나이로 보내고 저장하지 않아요.';")
rep('<p class="note" id="note">기록은 내 계정에만 저장돼요. 사진은 읽는 데만 쓰고 저장하지 않아요.</p>',
    '<p class="note" id="note">기록은 이 기기 브라우저에만 저장돼요. 사진은 읽을 때만 제미나이로 보내고 저장하지 않아요.</p>')
# the app waits up to 10 s for the account store; there is none here, so fall back right away
rep("if (!d || !u) { clearTimeout(failTimer); useLocal('로그인하지 않았거나 기록 저장소를 쓸 수 없어요.'); return; }",
    "if (!d || !u) { clearTimeout(failTimer); useLocal(''); return; }")

# user-facing name of the reader
s = s.replace('Claude', 'AI')
# a missing key hides the read buttons; point to the settings instead of "AI를 쓸 수 없어"
s = s.replace('AI를 쓸 수 없어', 'API 키가 없어(⚙ 설정)')
# 429 from Gemini's free tier: per-minute or daily quota (daily resets at midnight Pacific, 16-17h in Korea)
s = s.replace('잠시 사용량이 많아요.', '무료 한도에 닿았어요(분당 또는 하루 한도, 하루 한도는 오후 5시쯤 초기화).')

# shared key locked with a password (made in the settings dialog, pasted into gh_vault.txt)
vault_path = os.path.join(here, 'gh_vault.txt')
vault = io.open(vault_path, encoding='utf-8').read().strip() if os.path.exists(vault_path) else ''
if vault and not re.fullmatch(r'gv1\.[A-Za-z0-9+/=]+', vault):
    sys.exit('gh_vault.txt is not a gv1 blob')
shim = shim.replace('__GM_VAULT__', vault)

# settings dialogs before the app's note, the Gemini runtime before the app script
rep('<p class="note" id="note">', settings + '<p class="note" id="note">')
rep('<script>\n{', shim + '<script>\n{')

out = os.path.join(here, '..', 'index.html')
io.open(out, 'w', encoding='utf-8', newline='').write(s)
print('wrote', os.path.normpath(out), len(s), 'chars')
