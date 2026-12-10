#!/usr/bin/env python3
"""Molde do Reel semanal Lisboa -> São Paulo (anúncio, 9:16, ~27 s).

Uso:
  ./fetch_assets.sh                      # baixa clipes + música do Coverr para ./assets
  python3 build_reel.py                  # lê params.json, gera out/reel_rota.mp4 e out/reel_perfil.mp4
  python3 build_reel.py --params outro.json --out pasta

Só os números mudam toda semana (params.json). Eles ficam em overlays de texto
renderizados por este script; nenhum valor ou data está queimado nos clipes.
As duas versões só diferem na cena final (CTA).
"""
import argparse, asyncio, json, os, subprocess, sys
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
NAVY, TEAL, LT, CREAM = "#0a1628", "#0a8f6a", "#19c496", "#f5f4f0"

BASE = f"""
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;background:transparent;font-family:'Inter',sans-serif;-webkit-font-smoothing:antialiased}}
.g{{position:absolute;inset:0}}
.wrap{{position:absolute;left:84px;right:84px}}
h1{{font-weight:900;color:#fff;letter-spacing:-1.5px;text-shadow:0 3px 18px rgba(10,22,40,.75),0 1px 3px rgba(10,22,40,.6)}}
p{{font-weight:700;color:{CREAM};text-shadow:0 2px 14px rgba(10,22,40,.8),0 1px 3px rgba(10,22,40,.6)}}
.lt{{color:{LT}}}
.foot{{position:absolute;left:84px;right:84px;top:1470px;white-space:nowrap;font-size:28px;font-weight:500;color:rgba(245,244,240,.78);letter-spacing:.2px}}
.pill{{display:inline-block;margin-top:56px;background:#fff;color:{TEAL};font-weight:900;font-size:54px;padding:28px 66px;border-radius:80px}}
</style>"""


def shade(a=.30, b=.88, mid=.40):
    return (f'<div class="g" style="background:linear-gradient(180deg,rgba(10,22,40,{a}) 0%,'
            f'rgba(10,22,40,{mid}) 40%,rgba(10,22,40,{b}) 72%,rgba(10,22,40,{min(b+.06,.96)}) 100%)"></div>')


def page(body):
    return "<!doctype html><html><body>" + BASE + body + "</body></html>"


def build_texts(P):
    eur = lambda n: f"€{n}"
    pick, typical, save = eur(P["genius_pick_eur"]), eur(P["typical_price_eur"]), eur(P["saving_eur"])
    days, date = P["trip_days"], P["price_date"]
    foot = f'<div class="foot">Preço encontrado em {date} · tarifas mudam o tempo todo</div>'
    O, D = P["origin"], P["destination"]
    T = {}
    T["s1"] = page(shade(.05, .45, .15) + '<div class="wrap" style="top:1010px">'
                   '<h1 style="font-size:100px;line-height:1.04">Brasileiros em Portugal:</h1></div>')
    T["s2"] = page(shade(.12, .55, .25) + f'''<div class="wrap" style="top:470px">
<p style="font-size:52px;line-height:1.15;color:#fff;white-space:nowrap">Passagem {O}–{D} por</p>
<h1 class="lt" style="font-size:330px;line-height:.98;letter-spacing:-12px;margin-top:6px">{pick}</h1>
<h1 style="font-size:104px;line-height:1.02;margin-top:4px">existe.</h1>
<p style="font-size:56px;line-height:1.2;margin-top:34px">Ida e volta, {days} dias.</p></div>''' + foot)
    T["s3"] = page(shade(.08, .55, .20) + '<div class="wrap" style="top:820px">'
                   '<h1 style="font-size:96px;line-height:1.06">Você só estava procurando <span class="lt">do jeito errado.</span></h1></div>' + foot)
    T["s4"] = page(shade(.08, .55, .20) + f'''<div class="wrap" style="top:760px">
<p style="font-size:70px;color:#fff;line-height:1.1">A maioria paga</p>
<h1 style="font-size:300px;line-height:1;letter-spacing:-10px;margin-top:6px">{typical}</h1></div>''' + foot)
    T["s5"] = page(shade(.08, .55, .20) + '<div class="wrap" style="top:760px">'
                   '<h1 style="font-size:82px;line-height:1.08">Sair um dia antes ou voltar um dia depois muda o preço em '
                   '<span class="lt">centenas de euros.</span></h1></div>')
    T["s6"] = page('<div class="g" style="background:linear-gradient(180deg,rgba(10,22,40,.55) 0%,rgba(10,22,40,.40) 38%,rgba(10,22,40,0) 62%,rgba(10,22,40,.10) 100%)"></div>' + f'''<div class="wrap" style="top:250px">
<h1 class="lt" style="font-size:320px;line-height:1;letter-spacing:-10px">{save}</h1>
<h1 style="font-size:70px;line-height:1.1;margin-top:18px">é a diferença entre ir esse ano ou esperar o próximo.</h1></div>''')
    T["s7"] = page(shade(.10, .55, .25) + '<div class="wrap" style="top:700px">'
                   '<h1 style="font-size:72px;white-space:nowrap;line-height:1.08">Você diz quando pode ir.</h1>'
                   '<p style="font-size:62px;line-height:1.16;margin-top:30px;color:#fff">O MytripGenius testa todas as combinações e te diz '
                   '<span class="lt">qual voo reservar.</span></p></div>')
    T["s8"] = page('<div class="g" style="background:rgba(10,22,40,.50)"></div>'
                   '<div class="wrap" style="top:760px"><h1 style="font-size:112px;line-height:1.05">Sempre existe um voo <span class="lt">melhor.</span></h1></div>')
    T["s9_rota"] = page('<div class="g" style="background:rgba(10,22,40,.52)"></div>'
                        '<div class="wrap" style="top:700px"><h1 style="font-size:92px;line-height:1.06">'
                        'Descubra quanto você economiza na sua viagem.</h1></div>')
    T["s9_perfil"] = page('<div class="g" style="background:rgba(10,22,40,.52)"></div>'
                          '<div class="wrap" style="top:640px"><h1 style="font-size:84px;line-height:1.08">'
                          'Siga <span class="lt">@mytripgenius</span> e aprenda a encontrar o melhor voo.</h1>'
                          '<div class="pill">Link na bio</div></div>')
    return T


# (nome, duração, [(clip, ss, dur, x0, dx)], fade-in do texto)
SCENES = [
    ("s1", 1.6, [("phone", 0.3, 1.6, 720, 60)], (0.05, 0.2)),
    ("s2", 3.8, [("phone", 1.8, 3.8, 740, 60)], (0.05, 0.2)),
    ("s3", 2.4, [("lisbon", 1.0, 2.4, 500, 120)], (0.10, 0.3)),
    ("s4", 2.8, [("walk", 1.0, 2.8, 600, 80)], (0.10, 0.3)),
    ("s5", 3.8, [("window", 1.0, 3.8, 720, 0)], (0.10, 0.3)),
    ("s6", 3.4, [("hug", 4.2, 3.4, 880, 0)], (0.10, 0.3)),
    ("s7", 4.2, [("phone", 4.4, 4.2, 800, 40)], (0.10, 0.3)),
    ("s8", 2.2, [("urban", 6.0, 2.2, 640, 40)], (0.10, 0.3)),
    ("s9", 3.1, [("phone", 0.5, 3.1, 720, 40)], (0.10, 0.3)),
]
MUSIC_START = 30  # s: pula a introdução calma da faixa
ENC = ["-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30", "-an"]


def run(cmd):
    subprocess.run(cmd, check=True)


def render_scene(assets, png, out, segs, dur, fade):
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for clip, ss, d, x0, dx in segs:
        cmd += ["-ss", str(ss), "-t", str(d), "-i", os.path.join(assets, clip + ".mp4")]
    cmd += ["-loop", "1", "-framerate", "30", "-t", str(dur), "-i", png]
    n = len(segs)
    parts = []
    for i, (clip, ss, d, x0, dx) in enumerate(segs):
        parts.append(f"[{i}:v]crop=608:1080:'{x0}+({dx})*t/{d}':0,{'eq=gamma=1.7:brightness=0.06,' if clip=='window' else ''}scale=1080:1920:flags=lanczos,fps=30,setsar=1,format=yuv420p[v{i}]")
    if n > 1:
        parts.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v]")
    else:
        parts[-1] = parts[-1].replace("[v0]", "[v]")
    parts.append(f"[{n}:v]format=rgba,fade=t=in:st={fade[0]}:d={fade[1]}:alpha=1[o]")
    parts.append(f"[v][o]overlay=0:0:format=auto,fade=t=in:st=0:d=0.1,fade=t=out:st={dur-0.1:.2f}:d=0.1,format=yuv420p")
    tmp = out + ".tmp.mp4"
    run(cmd + ["-filter_complex", ";".join(parts)] + ENC + [tmp])
    os.replace(tmp, out)


async def make_overlays(T, d):
    os.makedirs(d, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        for k, html in T.items():
            await pg.set_content(html)
            await pg.wait_for_timeout(150)
            await pg.screenshot(path=os.path.join(d, k + ".png"), omit_background=True)
        await b.close()


def concat(files, out, work):
    lst = os.path.join(work, "list.txt")
    with open(lst, "w") as f:
        for x in files:
            f.write(f"file '{os.path.abspath(x)}'\n")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])


def add_music(video, music, out, total):
    af = (f"[1:a]atrim={MUSIC_START}:{MUSIC_START+total},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.6,"
          f"afade=t=out:st={total-1.6:.2f}:d=1.6,volume=1.0[a]")
    run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", music, "-filter_complex", af, "-map", "0:v", "-map", "[a]",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--params", default=os.path.join(HERE, "params.json"))
    ap.add_argument("--out", default=os.path.join(HERE, "out"))
    ap.add_argument("--assets", default=os.path.join(HERE, "assets"))
    a = ap.parse_args()
    P = json.load(open(a.params))
    work = os.path.join(a.out, "work")
    os.makedirs(work, exist_ok=True)
    T = build_texts(P)
    asyncio.run(make_overlays(T, os.path.join(work, "ov")))
    total = sum(s[1] for s in SCENES)
    scene_files = {}
    for name, dur, segs, fade in SCENES:
        keys = ["s9_rota", "s9_perfil"] if name == "s9" else [name]
        for k in keys:
            out = os.path.join(work, k + ".mp4")
            render_scene(a.assets, os.path.join(work, "ov", k + ".png"), out, segs, dur, fade)
            scene_files[k] = out
    common = [scene_files[f"s{i}"] for i in range(1, 9)]
    for ver in ("rota", "perfil"):
        silent = os.path.join(work, f"{ver}_silent.mp4")
        concat(common + [scene_files[f"s9_{ver}"]], silent, work)
        add_music(silent, os.path.join(a.assets, "music.mp3"), os.path.join(a.out, f"reel_{ver}.mp4"), total)
        print("ok", ver)


if __name__ == "__main__":
    main()
