"""Carrossel ilustrado com telas de chat (série IA na rotina). Uso: python3 telas.py spec.json pasta"""
import sys, json, base64, os
sys.path.insert(0, '/home/claude/proftati-midia/tools')
import carrossel as C
from playwright.sync_api import sync_playwright
Y, K = C.Y, C.K
CSS = C.css() + f'''
.win{{position:absolute;left:70px;right:70px;background:#fff;border-radius:28px;box-shadow:0 14px 40px rgba(0,0,0,.13);overflow:hidden}}
.bar{{height:58px;background:#F1ECE0;display:flex;align-items:center;padding:0 24px;gap:10px;font-size:22px;font-weight:800;color:#7A6F5C}}
.dot{{width:14px;height:14px;border-radius:50%;background:#D9CFBB}}
.msgs{{padding:26px 28px 30px}}
.m{{border-radius:26px;padding:20px 26px;font-size:29px;line-height:1.36;margin-top:18px;max-width:88%}}
.eu{{background:{K};color:#fff;margin-left:auto;border-bottom-right-radius:6px}}
.ia{{background:#F6F2E8;border-bottom-left-radius:6px}}
.who{{font-size:18px;font-weight:800;letter-spacing:.14em;opacity:.6;margin-bottom:6px}}
.ln{{height:16px;border-radius:8px;background:#E2DACA;margin-top:12px}}
.stamp{{position:absolute;border:7px solid #C8402E;color:#C8402E;font-family:R;font-size:54px;padding:4px 24px;border-radius:14px;transform:rotate(-8deg);background:rgba(255,255,255,.9)}}
.ok{{border:7px solid #2E7D4F;color:#2E7D4F}}
.nota{{position:absolute;left:80px;right:80px;font-size:32px;line-height:1.4;color:#4A4234}}
.c1{{background:#FBE3A6}} .c2{{background:#CFE8D5}} .c3{{background:#D7E3F7}} .c4{{background:#F4D3CF}} .c5{{background:#E6DAF3}}
.mk{{color:{K};border-radius:8px;padding:2px 8px;-webkit-box-decoration-break:clone}}
.chip{{display:inline-block;font-size:24px;font-weight:800;padding:8px 16px;border-radius:10px;margin:8px 8px 0 0}}
'''
def head(s, n, N, serie):
    return (f'<div class="grid"></div><span class="serie">{serie} · {n}/{N}</span>'
            f'<div style="position:absolute;left:80px;right:80px;top:130px"><span class="tag">{s["tag"]}</span>'
            f'<h1 style="margin-top:26px;font-size:{s.get("fz",64)}px">{s["titulo"]}</h1></div>')
def msg(m):
    cls = 'eu' if m['who'] == 'eu' else 'ia'
    lab = 'EU' if m['who'] == 'eu' else 'IA'
    body = m.get('text', '') + ''.join(f'<div class="ln" style="width:{w}%"></div>' for w in m.get('linhas', []))
    return f'<div class="m {cls}"><div class="who">{lab}</div>{body}</div>'
def slide(s, n, N, serie, foto):
    t = s['t']
    if t == 'capa':
        rec = base64.b64encode(open(s['recorte'], 'rb').read()).decode()
        return (f'<div class="grid"></div><span class="serie">{serie}</span>'
          f'<div style="position:absolute;left:80px;top:60px"><span class="tag">{s["tag"]}</span></div>'
          f'<div style="position:absolute;right:60px;top:310px;width:470px;height:470px;border-radius:50%;background:{Y}"></div>'
          f'<img src="data:image/png;base64,{rec}" style="position:absolute;right:75px;top:255px;height:545px;object-fit:contain">'
          f'<div class="win" style="left:70px;right:auto;width:600px;top:165px;background:transparent;box-shadow:none;overflow:visible">'
          f'<div class="m eu" style="margin-left:0;max-width:100%;font-size:32px">{"<div class=who>EU</div>"+s["pedido"]}</div>'
          f'<div class="m ia" style="max-width:90%;background:#fff;box-shadow:0 10px 30px rgba(0,0,0,.12);margin-top:26px"><div class="who">IA</div>'
          + ''.join(f'<div class="ln" style="width:{w}%"></div>' for w in (92, 78, 88, 64, 84)) + '</div></div>'
          f'<div class="stamp" style="left:140px;top:470px">{s["carimbo"]}</div>'
          f'<div style="position:absolute;left:80px;right:80px;top:850px"><h1 style="font-size:{s.get("fz",78)}px">{s["titulo"]}</h1>'
          f'<p style="font-size:36px;margin-top:24px;color:#4A4234">{s["sub"]}</p></div>')
    if t == 'chat':
        top = s.get('top', 380)
        stamp = ''
        if s.get('carimbo'):
            cl = 'stamp ok' if s.get('bom') else 'stamp'
            stamp = f'<div class="{cl}" style="right:110px;top:{s.get("cy", top+260)}px">{s["carimbo"]}</div>'
        nota = f'<p class="nota" style="bottom:120px">{s["nota"]}</p>' if s.get('nota') else ''
        return (head(s, n, N, serie) + f'<div class="win" style="top:{top}px"><div class="bar"><span class="dot"></span><span class="dot"></span><span class="dot"></span>&nbsp; {s.get("app","Conversa com a IA")}</div>'
                f'<div class="msgs">{"".join(msg(m) for m in s["msgs"])}</div></div>{stamp}{nota}')
    if t == 'prompt':
        chips = ''.join(f'<span class="chip c{i+1}">{i+1}. {l}</span>' for i, (l, _) in enumerate(s['partes']))
        txt = ' '.join(f'<span class="mk c{i+1}">{x}</span>' for i, (_, x) in enumerate(s['partes']))
        return (head(s, n, N, serie) + f'<div class="win" style="top:{s.get("top",370)}px"><div class="bar"><span class="dot"></span><span class="dot"></span><span class="dot"></span>&nbsp; Conversa com a IA</div>'
                f'<div class="msgs"><div class="m eu" style="background:#fff;color:{K};border:3px solid {K};max-width:100%;font-size:30px;line-height:1.75"><div class="who">EU</div>{txt}</div></div></div>'
                f'<div style="position:absolute;left:80px;right:80px;bottom:120px">{chips}</div>')
    return C.guia(s, serie, n, N, foto)
spec = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
N = len(spec['slides'])
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width':1080,'height':1350})
    for i, s in enumerate(spec['slides'], 1):
        html = f'<html><head><style>{CSS}</style></head><body>{slide(s, i, N, spec["serie"], spec.get("foto"))}{C.foot(False, i==N)}</body></html>'
        pg.set_content(html); pg.wait_for_timeout(300); pg.screenshot(path='/tmp/s.png')
        from PIL import Image; Image.open('/tmp/s.png').convert('RGB').save(f'{out}/{i:02d}.jpg', quality=92)
    b.close()
print('ok', N)
