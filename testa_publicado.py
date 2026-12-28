#!/usr/bin/env python3
"""Confere o Bingo da Família publicado em https://heverus.github.io/bingo/ (versão no ar)."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = "https://heverus.github.io/bingo/"
CHROME = "/home/administrator/.hermes/tools/chromium-1254/chrome-linux64/chrome"
SHOTS = Path(__file__).resolve().parent / "shots"
FALHAS, ERROS = [], []


def confere(nome, ok, det=""):
    print(("  OK   " if ok else "  FALHA") + " " + nome + ((" — " + str(det)) if det else ""))
    if not ok:
        FALHAS.append(nome)


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"])
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True,
                        has_touch=True, locale="pt-BR")
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: ERROS.append("pageerror: " + str(e)))
    pg.on("console", lambda m: ERROS.append("console: " + m.text) if m.type == "error" else None)
    r = pg.goto(URL, wait_until="load")
    print("1. No ar")
    confere("HTTP 200", r.status == 200, r.status)
    confere("título", "Bingo da Família" in pg.title())
    pg.wait_for_timeout(900)
    confere("sem rolagem horizontal", pg.evaluate("document.documentElement.scrollWidth - innerWidth") == 0)

    print("2. PWA instalável")
    man = pg.evaluate("fetch('manifest.webmanifest').then(r => r.json())")
    confere("manifest vertical + ícones + atalhos", man["display"] == "standalone" and len(man["icons"]) == 3 and len(man["shortcuts"]) == 2)
    confere("service worker ativo", pg.evaluate("navigator.serviceWorker.ready.then(r => !!r.active)") is True)
    cdp = ctx.new_cdp_session(pg)
    erros_inst = [e for e in cdp.send("Page.getInstallabilityErrors").get("installabilityErrors", []) if e.get("errorId") != "in-incognito"]
    confere("Chrome considera instalável", erros_inst == [], erros_inst)
    confere("assetlinks com o pacote do bingo",
            pg.evaluate("fetch('https://heverus.github.io/.well-known/assetlinks.json').then(r => r.text()).then(t => t.includes('br.com.heverus.bingo'))"))

    print("3. Fluxo publicado")
    pg.click('[data-act="abrirNovo"]')
    pg.wait_for_selector("#novoNome")
    pg.fill("#novoNome", "Teste no ar")
    pg.click('[data-act="criar"][data-v="75"]')
    pg.wait_for_selector('[data-act="abrirGerar"]')
    pg.click('[data-act="abrirGerar"]')
    pg.click('[data-act="qtdChip"][data-v="10"]')
    pg.click('[data-act="gerarCartelas"]')
    pg.wait_for_timeout(500)
    confere("10 cartelas geradas no ar", pg.locator(".miniCart").count() == 10)
    pg.click('[data-act="aba"][data-v="sortear"]')
    for _ in range(6):
        pg.click('[data-act="sortear"]')
        pg.wait_for_timeout(110)
    pg.wait_for_timeout(500)
    confere("6 números sorteados", pg.evaluate("window.__bingo.DB().bingos[0].sorteados.length") == 6)
    pg.screenshot(path=str(SHOTS / "publicado-sortear.png"))
    pg.click('[data-act="aba"][data-v="conferir"]')
    pg.wait_for_selector('[data-act="padrao"]')
    confere("painel de conferência abre", "Padrão da rodada" in pg.inner_text("main"))
    confere("zero erros de JS", not ERROS, ERROS[:4])
    b.close()

print("\n" + ("PUBLICADO OK" if not FALHAS else f"FALHAS: {FALHAS}"))
sys.exit(1 if FALHAS else 0)
