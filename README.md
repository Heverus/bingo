# Bingo da Família — sortear, cartelas e bingo validado

PWA mobile-first em **HTML/CSS/JS único, sem build e sem backend**: gera cartelas de **75 bolas**
(B-I-N-G-O 5×5 com centro LIVRE) e de **90 bolas** (3 linhas × 9 colunas), sorteia com animação,
confere e **valida** o bingo de qualquer cartela e ainda imprime/PDF ou compartilha imagem.
Funciona 100% offline — não há CDN, não há login, nada sai do aparelho.

- **No ar:** https://heverus.github.io/bingo/ · **Repo:** https://github.com/Heverus/bingo
- **Pacote Android (Play):** `loja/android/bingo-1.0.0.aab` (assinado) · APK de teste: `loja/android/bingo-1.0.0.apk`
- **Guia do Play:** `loja/LEIA_ME_GOOGLE_PLAY.md` · material: `loja/material-google-play.zip`

## Estrutura

- `index.html` — o app completo (CSS, JS e ícones SVG embutidos)
- `manifest.webmanifest` — PWA standalone, ícones 192/512/maskable, atalhos "Sortear" e "Novo bingo"
- `sw.js` — service worker: casca do app em cache (offline total)
- `privacidade.html` — política de privacidade (exigida pelo Google Play e linkada no app)
- `icons/` — 192, 512, maskable, apple-touch, play-512 (`tools/gerar_icones.py`)
- `og-image.jpg`, `loja/grafico-destaque.png` — `tools/gerar_midias.py`
- `testa_app.py` — verificação em Chromium real (390×844): invariantes das cartelas, sorteio, padrões, UI, impressão, PWA, offline
- `testa_publicado.py` — confere a versão no ar (manifest, SW, instalável, fluxo, assetlinks)
- `publicar_github.py` — cria o repo `bingo` e liga o Pages
- `publicar_raiz.py` — publica/atualiza `heverus.github.io/.well-known/assetlinks.json` (raiz do TWA)
- `loja/` — textos, ícone, gráfico, capturas 1080×1920, `gerar_capturas.py`, `android/` (TWA)

## Regras do jogo (o que o app garante)

**Cartela de 75 bolas** — 5×5, colunas nos intervalos B 1–15, I 16–30, N 31–45, G 46–60, O 61–75,
centro LIVRE; 24 números distintos; nenhuma cartela repetida.

**Cartela de 90 bolas** — 3 linhas × 9 colunas, 15 números, 5 por linha, 1 a 3 números por coluna,
cada coluna dentro da sua dezena (1–10, 11–20, …, 81–90); nenhuma repetida.

**Sorteio** — números aleatórios criptográficos (`crypto.getRandomValues`), sem repetição; "Desfazer"
devolve a última bola; "Automático" sorteia a cada 5 s; voz do sorteio opcional (SpeechSynthesis pt-BR).

**Padrões** — 75: linha, coluna, diagonal, X, 4 cantos, cartela cheia · 90: linha, cartela cheia.

**Conferência** — `checa()` calcula quantos números faltam para cada padrão em cada cartela e lista as
cartelas que já bateram bingo. "Validar" só é liberado se o padrão da rodada estiver completo; grava
cartela, padrão, linha/coluna vencedora, número de bolas sorteadas e horário, e dispara confete + card
compartilhável (PNG 1080×1350 gerado em canvas).

**Impressão** — `Imprimir / PDF` monta as cartelas em folha A4 (2 por página nas de 75, 3 por página nas
de 90) e usa o diálogo do sistema (no Android: "Salvar como PDF").

## Editar

- Cores: bloco `:root` no `<style>` (fundo azul-marinho `#0A1024`, ouro `#F2C14E`, papel `#FBF6E9`).
- Métricas opcionais: `CONFIG.POSTHOG_KEY` no início do `<script>` (vazio = desligado).

## Testar

```bash
python3 testa_app.py         # 40+ verificações: invariantes, padrões, UI, impressão, PWA, offline
python3 testa_publicado.py   # confere a URL publicada
python3 loja/gerar_capturas.py   # refaz as capturas 1080x1920 do Google Play
```

## Publicar (grátis)

```bash
python3 publicar_github.py --repo bingo
python3 publicar_raiz.py --pacote br.com.heverus.bingo --fingerprint "<SHA-256 da chave>"
```

## Google Play

Conta de desenvolvedor: **US$ 25 uma vez** (não é grátis); conta pessoal nova exige **12 testadores por
14 dias** em teste fechado antes da produção; apps novos precisam de **targetSdk 36** (o AAB já está em 36).
Passo a passo completo em `loja/LEIA_ME_GOOGLE_PLAY.md`.
