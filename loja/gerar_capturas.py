#!/usr/bin/env python3
"""Gera as capturas de celular do Google Play (1080x1920) em loja/capturas/."""
import functools, http.server, mimetypes, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "loja" / "capturas"
SAIDA.mkdir(parents=True, exist_ok=True)
PORTA = 8778
CHROME = "/home/administrator/.hermes/tools/chromium-1254/chrome-linux64/chrome"
mimetypes.add_type("application/manifest+json", ".webmanifest")


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def main():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORTA), functools.partial(H, directory=str(RAIZ)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"])
        ctx = b.new_context(viewport={"width": 360, "height": 640}, device_scale_factor=3, is_mobile=True,
                            has_touch=True, locale="pt-BR")
        pg = ctx.new_page()
        pg.goto(f"http://127.0.0.1:{PORTA}/index.html", wait_until="load")
        pg.wait_for_timeout(300)

        # estado de exemplo: Natal 2026, 30 cartelas, 12 números (linha 1 da cartela 1 completa)
        pg.evaluate("""() => {
          const B = window.__bingo;
          localStorage.clear();
          const b = B.novoBingo('Natal 2026', 75);
          B.gerarCartelas(b, 30);
          b.padrao = 'linha';
          const linha = b.cartelas[0].nums.slice(0, 5);
          const extras = [3, 17, 29, 41, 52, 63, 70].filter(n => !linha.includes(n));
          b.sorteados = [...linha, ...extras.slice(0, 7)];
          B.UI().view = 'jogo'; B.UI().aba = 'sortear';
          B.render();
        }""")
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(SAIDA / "01-sortear.png"))

        pg.evaluate("window.scrollTo(0, 420)")
        pg.wait_for_timeout(250)
        pg.screenshot(path=str(SAIDA / "02-tabuleiro.png"))
        pg.evaluate("window.scrollTo(0, 0)")

        pg.evaluate("window.__bingo.UI().aba='cartelas'; window.__bingo.render()")
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(SAIDA / "03-cartelas.png"))

        pg.evaluate("window.scrollTo(0, 260)")
        pg.wait_for_timeout(200)
        pg.screenshot(path=str(SAIDA / "04-cartelas-grade.png"))
        pg.evaluate("window.scrollTo(0, 0)")

        pg.click('[data-act="verCartela"]')
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(SAIDA / "05-conferir-cartela.png"))
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(250)

        pg.evaluate("window.__bingo.UI().aba='conferir'; window.__bingo.render()")
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(SAIDA / "06-conferir-painel.png"))

        # valida o bingo (confete) e volta para o painel
        pg.evaluate("""() => {
          const B = window.__bingo; const b = B.DB().bingos[0];
          B.validarBingo(b.cartelas[0].id);
        }""")
        pg.wait_for_timeout(700)
        pg.screenshot(path=str(SAIDA / "07-bingo.png"))
        pg.wait_for_timeout(2200)

        # home com bingo salvo
        pg.evaluate("window.__bingo.UI().view='home'; window.__bingo.UI().aba='sortear'; window.__bingo.render()")
        pg.wait_for_timeout(300)
        pg.evaluate("window.scrollTo(0, 0)")
        pg.screenshot(path=str(SAIDA / "08-inicio.png"))

        # bingo de 90 bolas
        pg.evaluate("""() => {
          const B = window.__bingo;
          const b = B.novoBingo('Festa Junina', 90);
          B.gerarCartelas(b, 12);
          const numeros = [7, 23, 38, 44, 51, 66, 72, 88, 12, 29];
          b.sorteados = numeros.slice();
          B.UI().view = 'jogo'; B.UI().aba = 'cartelas'; B.render();
        }""")
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(SAIDA / "09-cartelas-90.png"))
        pg.evaluate("window.__bingo.UI().aba='sortear'; window.__bingo.render()")
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(SAIDA / "10-sortear-90.png"))
        b.close()
    print("capturas em", SAIDA)
    for f in sorted(SAIDA.glob("*.png")):
        print(" ", f.name, f.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
