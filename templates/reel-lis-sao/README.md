# Molde do Reel semanal Lisboa → São Paulo (anúncio)

Reel 9:16 de ~27 s, só texto na tela e música, feito com clipes reais do Coverr. Duas versões que só diferem na cena final (CTA):

- **ROTA (51.1):** "Descubra quanto você economiza na sua viagem." sem pílula "Link na bio". Botão do anúncio: Saiba mais.
- **PERFIL (51.2):** "Siga @mytripgenius e aprenda a encontrar o melhor voo." com pílula "Link na bio". Botão: Visitar perfil do Instagram.

## Como gerar com números novos
1. Edite `params.json` com os valores da página da rota (Genius Pick, Preço Típico, economia € e %, dias, nº de meses, data do preço).
   Nunca coloque datas de ida e volta no vídeo.
2. `./fetch_assets.sh` baixa os clipes e a música do Coverr para `./assets` (os arquivos não ficam no repositório).
3. `python3 build_reel.py` gera `out/reel_rota.mp4` e `out/reel_perfil.mp4`.
   Opções: `--params outro.json --out pasta --assets pasta`.

Requisitos: Python 3, ffmpeg, Playwright (chromium) e a fonte Inter instalada.

## Notas
- Os números e a data vivem só nos overlays de texto renderizados pelo script; nenhum valor está queimado nos clipes.
- Rodapé nas cenas 2–4: "Preço encontrado em <data> · tarifas mudam o tempo todo".
- Regras de copy: "Preço Típico", "Genius Pick", "dias"; sem "análise", "janela de viagem", "flexibilidade", "noites".
- Música Coverr "Discover": confirmar a licença para uso em anúncio pago.
- O clipe do abraço (`hug`) mostra outras pessoas que não a protagonista; troque em `clips.json` se aparecer um melhor.
