#!/usr/bin/env python3
"""Verificação do Bingo da Família em Chromium real (viewport de celular 390x844).

Confere geração de cartelas (75 e 90 bolas) com invariantes matemáticos, sorteio sem repetição,
detecção de todos os padrões, fluxo real de UI (criar → gerar → sortear → conferir → validar),
impressão, imagem de compartilhamento, persistência, PWA e offline. Salva capturas em shots/.

Uso: python3 testa_app.py
"""
import functools, http.server, json, mimetypes, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent
PORTA = 8775
CHROME = "/home/administrator/.hermes/tools/chromium-1254/chrome-linux64/chrome"
SHOTS = RAIZ / "shots"
SHOTS.mkdir(exist_ok=True)
ERROS, FALHAS = [], []
mimetypes.add_type("application/manifest+json", ".webmanifest")


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def servidor():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORTA), functools.partial(Handler, directory=str(RAIZ)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def confere(nome, ok, det=""):
    print(("  OK   " if ok else "  FALHA") + " " + nome + ((" — " + str(det)) if det else ""))
    if not ok:
        FALHAS.append(nome)


def main():
    servidor()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"])
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True,
                            has_touch=True, locale="pt-BR")
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: ERROS.append("pageerror: " + str(e)))
        pg.on("console", lambda m: ERROS.append("console: " + m.text) if m.type == "error" else None)
        pg.goto(f"http://127.0.0.1:{PORTA}/index.html", wait_until="load")
        pg.wait_for_timeout(500)

        print("1. Início")
        confere("título", "Bingo da Família" in pg.title())
        confere("marca no topo", pg.locator(".marca").count() == 1)
        confere("sem overflow horizontal", pg.evaluate("document.documentElement.scrollWidth - innerWidth") == 0)
        pg.screenshot(path=str(SHOTS / "01-home.png"))

        print("2. Geração de cartelas (invariantes)")
        r = pg.evaluate("""() => {
          const B = window.__bingo;
          const out = {c75: [], c90: []};
          for (let i = 0; i < 400; i++) out.c75.push(B.novaCartela75());
          for (let i = 0; i < 300; i++) out.c90.push(B.novaCartela90());
          return out;
        }""")
        c75 = r["c75"]
        ok75 = all(len(c) == 25 and c[12] == 0 and len({v for v in c if v}) == 24 for c in c75)
        col_ok = all(all(((c[r * 5 + col] - 1) // 15) == col for r in range(5) for col in range(5) if c[r * 5 + col]) for c in c75)
        rng_ok = all(all(1 <= v <= 75 for v in c if v) for c in c75)
        confere("75: 24 números + LIVRE, todos distintos", ok75)
        confere("75: cada coluna dentro da sua faixa (B/I/N/G/O)", col_ok and rng_ok)
        confere("75: cartelas diferentes entre si", len({tuple(sorted(x for x in c if x)) for c in c75}) > 390)

        c90 = r["c90"]
        ok90 = all(len(c) == 3 and all(len(row) == 9 for row in c) and sum(1 for row in c for v in row if v) == 15 for c in c90)
        rows5 = all(all(sum(1 for v in row if v) == 5 for row in c) for c in c90)
        col13 = all(all(1 <= sum(1 for row in c if row[col]) <= 3 for col in range(9)) for c in c90)
        colr = all(all((v - 1) // 10 == col for row in c for col, v in enumerate(row) if v) for c in c90)
        confere("90: 3×9 com 15 números e 5 por linha", ok90 and rows5)
        confere("90: 1 a 3 números por coluna, na faixa certa", col13 and colr)
        confere("90: cartelas distintas", len({tuple(sorted(v for row in c for v in row if v)) for c in c90}) > 290)

        print("3. Sorteio e padrões (unidade)")
        u = pg.evaluate("""() => {
          const B = window.__bingo;
          const c = B.novaCartela75();
          const linha0 = c.slice(0, 5);
          const col0 = [0, 1, 2, 3, 4].map(r => c[r * 5]);
          const diag = [0, 1, 2, 3, 4].map(i => c[i * 5 + i]);
          const cantos = [c[0], c[4], c[20], c[24]];
          const b = { tipo: 75, sorteados: [], padrao: 'linha' };
          const cart = { nums: c };
          const res = {};
          b.sorteados = linha0.slice(); res.linha = B.checa(b, cart, 'linha');
          res.linhaFalta = B.checa({ ...b, sorteados: linha0.slice(0, 4) }, cart, 'linha');
          b.sorteados = col0.slice(); res.coluna = B.checa(b, cart, 'coluna');
          b.sorteados = diag.slice(); res.diagonal = B.checa(b, cart, 'diagonal');
          b.sorteados = [...new Set([...diag, ...[0,1,2,3,4].map(i => c[i * 5 + (4 - i)])])]; res.x = B.checa(b, cart, 'x');
          b.sorteados = cantos.slice(); res.cantos = B.checa(b, cart, 'cantos');
          b.sorteados = c.filter(Boolean); res.cheia = B.checa(b, cart, 'cheia');
          res.quaseCheia = B.checa({ ...b, sorteados: c.filter(Boolean).slice(0, 20) }, cart, 'cheia');
          // 90 bolas
          const t = B.novaCartela90();
          const b9 = { tipo: 90, sorteados: [], padrao: 'linha' };
          b9.sorteados = t[1].filter(Boolean);
          res.n90linha = B.checa(b9, { nums: t }, 'linha');
          b9.sorteados = t.flat().filter(Boolean);
          res.n90cheia = B.checa(b9, { nums: t }, 'cheia');
          return res;
        }""")
        confere("linha completa = bingo; com 4 de 5 faltam 1", u["linha"]["ok"] and u["linha"]["onde"] == "linha 1" and u["linhaFalta"]["faltam"] == 1)
        confere("coluna, diagonal, X, 4 cantos e cartela cheia", all(u[k]["ok"] for k in ("coluna", "diagonal", "x", "cantos", "cheia")))
        confere("cartela cheia com 20 números faltam 4", u["quaseCheia"]["faltam"] == 4)
        confere("90 bolas: linha e cartela cheia", u["n90linha"]["ok"] and u["n90cheia"]["ok"])

        seq = pg.evaluate("""() => {
          const B = window.__bingo;
          const b = B.novoBingo('Teste', 75);
          for (let i = 0; i < 75; i++) B.sortear();
          const s = B.DB().bingos[0].sorteados.slice();
          B.sortear();
          const depois = B.DB().bingos[0].sorteados.length;
          return { s, depois };
        }""")
        confere("75 sorteios = 1..75 sem repetição", sorted(seq["s"]) == list(range(1, 76)))
        confere("não sorteia além das 75 bolas", seq["depois"] == 75)

        print("4. Fluxo real na interface")
        pg.evaluate("localStorage.clear()")
        pg.reload(wait_until="load")
        pg.wait_for_timeout(400)
        pg.click('[data-act="abrirNovo"]')
        pg.wait_for_selector("#novoNome")
        pg.fill("#novoNome", "Natal 2026")
        pg.click('[data-act="criar"][data-v="75"]')
        pg.wait_for_selector('[data-act="abrirGerar"]')
        confere("criar leva para a aba Cartelas", pg.evaluate("window.__bingo.UI().aba") == "cartelas")
        pg.click('[data-act="abrirGerar"]')
        pg.wait_for_selector("#qtdCartelas")
        pg.click('[data-act="qtdChip"][data-v="30"]')
        pg.click('[data-act="gerarCartelas"]')
        pg.wait_for_timeout(600)
        confere("30 cartelas geradas", pg.locator(".miniCart").count() == 30, pg.locator(".miniCart").count())
        confere("cada cartela tem 25 células", pg.locator(".miniCart").first.locator(".cart75 .cc").count() == 25)
        pg.screenshot(path=str(SHOTS / "02-cartelas.png"))

        pg.click('[data-act="aba"][data-v="sortear"]')
        pg.wait_for_selector('[data-act="sortear"]')
        for _ in range(5):
            pg.click('[data-act="sortear"]')
            pg.wait_for_timeout(120)
        pg.wait_for_timeout(700)
        est = pg.evaluate("({n: window.__bingo.DB().bingos[0].sorteados.length, ult: window.__bingo.DB().bingos[0].sorteados.slice(-1)[0]})")
        confere("5 números sorteados", est["n"] == 5, est)
        confere("bola atual mostra o número", str(est["ult"]) in pg.inner_text(".bola"))
        confere("tabuleiro marca 5 células", pg.locator(".cel.on, .cel.ult").count() >= 5, pg.locator(".cel.on, .cel.ult").count())
        pg.screenshot(path=str(SHOTS / "03-sortear.png"))
        pg.click('[data-act="desfazer"]')
        pg.wait_for_timeout(200)
        confere("desfazer devolve 1 número", pg.evaluate("window.__bingo.DB().bingos[0].sorteados.length") == 4)

        print("5. Conferir e validar bingo")
        pg.click('[data-act="aba"][data-v="conferir"]')
        pg.wait_for_selector('[data-act="padrao"][data-v="linha"]')
        # prepara: completa a linha 1 da cartela 1
        pg.evaluate("""() => {
          const B = window.__bingo;
          const b = B.DB().bingos[0];
          const c = b.cartelas[0];
          b.padrao = 'linha';
          b.sorteados = c.nums.slice(0, 5).filter(Boolean);
          B.render();
        }""")
        pg.wait_for_timeout(300)
        confere("cartela com bingo aparece no painel", "com bingo" in pg.inner_text("main").lower(), pg.inner_text("main")[:120].replace("\n", " "))
        pg.fill("#nCartela", "1")
        pg.click('[data-act="conferirNum"]')
        pg.wait_for_selector('[data-act="validar"]')
        pg.screenshot(path=str(SHOTS / "04-conferir-sheet.png"))
        pg.click('[data-act="validar"]')
        pg.wait_for_timeout(500)
        v = pg.evaluate("window.__bingo.DB().bingos[0].validacao")
        confere("bingo validado e gravado", v and v["cartela"] == 1 and v["onde"] == "linha 1" and v["numeros"] == 5, v)
        confere("banner de bingo visível", "BINGO" in pg.inner_text("main") or "Bingo validado" in pg.inner_text("main"))
        pg.screenshot(path=str(SHOTS / "05-bingo-validado.png"))

        print("6. Imagem de compartilhamento")
        dim = pg.evaluate("""() => { const B = window.__bingo; const b = B.DB().bingos[0];
          const cv1 = B.imagemCartela(b, b.cartelas[0], 'cartela'); const cv2 = B.imagemCartela(b, b.cartelas[0], 'bingo');
          return { w: cv1.width, h: cv1.height, d1: cv1.toDataURL('image/png').length, d2: cv2.toDataURL('image/png').length }; }""")
        confere("canvas 1080x1350 gerado", dim["w"] == 1080 and dim["h"] == 1350 and dim["d1"] > 50000 and dim["d2"] > 50000, dim)

        print("7. Impressão")
        pg.evaluate("window.print = () => { window.__printChamado = true; }")
        pg.click('[data-act="aba"][data-v="cartelas"]')
        pg.wait_for_selector('[data-act="imprimir"]')
        pg.click('[data-act="imprimir"]')
        pg.wait_for_timeout(300)
        imp = pg.evaluate("({chamado: !!window.__printChamado, carts: document.querySelectorAll('#print .p-cart').length, cels: document.querySelectorAll('#print .p-c').length})")
        confere("imprimir gerou 30 cartelas com 25 células", imp["chamado"] and imp["carts"] == 30 and imp["cels"] == 30 * 25, imp)
        pg.emulate_media(media="print")
        pg.wait_for_timeout(200)
        confere("no modo impressão só a folha aparece", pg.locator(".app").is_hidden() and pg.locator("#print").is_visible())
        pg.screenshot(path=str(SHOTS / "06-impressao.png"), full_page=False)
        pg.emulate_media(media="screen")

        print("8. Cartela individual (sheet) + dono")
        pg.click('[data-act="verCartela"]')
        pg.wait_for_selector("#donoCartela")
        pg.fill("#donoCartela", "Tia Maria")
        pg.wait_for_timeout(150)
        confere("nome do dono salvo", pg.evaluate("window.__bingo.DB().bingos[0].cartelas[0].dono") == "Tia Maria")
        pg.screenshot(path=str(SHOTS / "07-cartela-sheet.png"))
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(200)

        print("9. Bingo de 90 bolas")
        pg.click('[data-act="irHome"]')
        pg.wait_for_timeout(200)
        pg.click('[data-act="abrirNovo"]')
        pg.fill("#novoNome", "Festa Junina")
        pg.click('[data-act="criar"][data-v="90"]')
        pg.wait_for_selector('[data-act="abrirGerar"]')
        pg.click('[data-act="abrirGerar"]')
        pg.click('[data-act="qtdChip"][data-v="10"]')
        pg.click('[data-act="gerarCartelas"]')
        pg.wait_for_timeout(500)
        confere("10 cartelas de 90 bolas", pg.locator(".miniCart").count() == 10)
        confere("cartela 90 tem 15 números", pg.locator(".miniCart").first.locator(".cart90 .cc:not(.vazio)").count() == 15)
        pg.screenshot(path=str(SHOTS / "08-cartelas90.png"))
        pg.click('[data-act="aba"][data-v="sortear"]')
        for _ in range(8):
            pg.click('[data-act="sortear"]')
            pg.wait_for_timeout(90)
        pg.wait_for_timeout(500)
        confere("tabuleiro 90 com 90 células", pg.locator(".tab90 .cel").count() == 90 and pg.locator(".tab90 .cel.on, .tab90 .cel.ult").count() >= 8)
        confere("bola sem letra no 90", pg.locator(".bola .let").inner_text().strip() == "")
        pg.screenshot(path=str(SHOTS / "09-sortear90.png"))

        print("10. Persistência, PWA e offline")
        pg.reload(wait_until="load")
        pg.wait_for_timeout(600)
        db = pg.evaluate("({bingos: window.__bingo.DB().bingos.length, cart: window.__bingo.DB().bingos[0].cartelas.length, dono: window.__bingo.DB().bingos[0].cartelas[0].dono})")
        confere("estado sobreviveu ao reload", db["bingos"] == 2 and db["cart"] == 10 and db["dono"] == "", db)

        man = pg.evaluate("fetch('manifest.webmanifest').then(r => r.json())")
        confere("manifest standalone + ícones + atalhos", man["display"] == "standalone" and len(man["icons"]) == 3 and len(man["shortcuts"]) == 2)
        confere("service worker ativo", pg.evaluate("navigator.serviceWorker.ready.then(r => !!r.active)") is True)
        pg.reload(wait_until="load")
        pg.wait_for_timeout(700)
        confere("SW controlando a página", pg.evaluate("!!navigator.serviceWorker.controller"))
        cdp = ctx.new_cdp_session(pg)
        erros_inst = [e for e in cdp.send("Page.getInstallabilityErrors").get("installabilityErrors", []) if e.get("errorId") != "in-incognito"]
        confere("instalável (sem erros reais)", erros_inst == [], erros_inst)
        ctx.set_offline(True)
        pg.reload(wait_until="load")
        pg.wait_for_timeout(800)
        confere("abre offline com os dados", pg.locator(".marca").count() == 1 and pg.evaluate("window.__bingo.DB().bingos.length") == 2)
        ctx.set_offline(False)
        pg.wait_for_timeout(300)

        print("11. Ajuda e privacidade")
        pg.click('[data-act="ir"][data-v="ajuda"]')
        pg.wait_for_timeout(200)
        confere("ajuda renderiza", "Quatro passos" in pg.inner_text("main"))
        pg.screenshot(path=str(SHOTS / "10-ajuda.png"))
        pv = ctx.new_page()
        pv.goto(f"http://127.0.0.1:{PORTA}/privacidade.html", wait_until="load")
        confere("privacidade acessível com contato", "Política de Privacidade" in pv.title() and "hcp001@gmail.com" in pv.inner_text("main"))
        pv.close()

        confere("zero erros de JS", not ERROS, ERROS[:4])
        b.close()
    print("\n" + ("TODOS OS TESTES PASSARAM" if not FALHAS else f"FALHAS: {FALHAS}"))
    return 1 if FALHAS else 0


if __name__ == "__main__":
    sys.exit(main())
