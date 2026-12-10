#!/usr/bin/env bash
# Baixa os clipes e a música listados em clips.json para ./assets (não vão para o repositório).
set -e
cd "$(dirname "$0")"; mkdir -p assets
python3 - <<'PY'
import json, subprocess, os
c = json.load(open('clips.json'))
for k, base in c['clips'].items():
    out = f'assets/{k}.mp4'
    if not os.path.exists(out):
        subprocess.check_call(['curl','-sL','-f','-m','180','-o',out,f'https://cdn.coverr.co/videos/{base}/1080p.mp4'])
m = c['music']; out = 'assets/' + m['file']
if not os.path.exists(out):
    subprocess.check_call(['curl','-sL','-f','-m','180','-o',out,m['url']])
print('assets ok')
PY
