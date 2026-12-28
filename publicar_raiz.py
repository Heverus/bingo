#!/usr/bin/env python3
"""Publica o repositório da raiz heverus.github.io (assetlinks.json dos TWAs + atalho para os apps).

O Android exige o Digital Asset Links na RAIZ do domínio:
  https://heverus.github.io/.well-known/assetlinks.json
Cada app TWA (pacote Android) tem uma entrada com o SHA-256 da chave de assinatura.

Uso:
  python3 publicar_raiz.py                                  # só publica o que está em ~/Sites/raiz-gh
  python3 publicar_raiz.py --pacote br.com.heverus.bingo --fingerprint "AA:BB:..."   # acrescenta/atualiza
  python3 publicar_raiz.py --listar                         # mostra pacotes e fingerprints
"""
import base64, json, os, subprocess, sys, time, urllib.error, urllib.request

TOKEN_PATHS = [os.path.expanduser("~/YT/segredos/token_github.txt"),
               os.path.expanduser("~/YT/segredos/token_Git.txt")]
SITE = os.path.expanduser("~/Sites/raiz-gh")
REPO = "heverus.github.io"
API = "https://api.github.com"
ARQ = os.path.join(SITE, ".well-known", "assetlinks.json")


def ler_token():
    for p in TOKEN_PATHS:
        try:
            t = open(p, encoding="utf-8").read().strip()
        except OSError:
            continue
        if t.startswith(("ghp_", "github_pat_", "gho_", "ghu_", "ghs_")):
            return t
    return ""


def api(path, token, method="GET", payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(API + path, data=data, method=method, headers={
        "Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
        "User-Agent": "heverus-raiz", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode() or "{}")
        except Exception:
            return e.code, {}


def ler():
    try:
        return json.load(open(ARQ))
    except Exception:
        return []


def gravar(lista):
    os.makedirs(os.path.dirname(ARQ), exist_ok=True)
    json.dump(lista, open(ARQ, "w"), indent=2)
    open(ARQ, "a").write("\n")


def main():
    a = sys.argv[1:]
    pacote = a[a.index("--pacote") + 1] if "--pacote" in a else ""
    fp = (a[a.index("--fingerprint") + 1] if "--fingerprint" in a else "").upper()

    if "--listar" in a:
        for e in ler():
            t = e.get("target", {})
            print(t.get("package_name"), "→", ", ".join(t.get("sha256_cert_fingerprints", [])) or "(sem chave)")
        return 0

    if pacote:
        lista = ler()
        entrada = next((e for e in lista if e.get("target", {}).get("package_name") == pacote), None)
        if entrada is None:
            entrada = {"relation": ["delegate_permission/common.handle_all_urls"],
                       "target": {"namespace": "android_app", "package_name": pacote, "sha256_cert_fingerprints": []}}
            lista.append(entrada)
        alvo = entrada["target"]
        fps = list(alvo.get("sha256_cert_fingerprints") or [])
        if fp and fp not in fps:
            fps.append(fp)
        alvo["sha256_cert_fingerprints"] = fps
        gravar(lista)
        print("assetlinks atualizado:", pacote, "→", len(entrada["target"]["sha256_cert_fingerprints"]), "chave(s)")

    tk = ler_token()
    code, user = api("/user", tk)
    if code != 200:
        print("TOKEN_INVALIDO"); return 2
    login = user["login"]

    code, r = api(f"/repos/{login}/{REPO}", tk)
    if code == 404:
        code, r = api("/user/repos", tk, "POST", {"name": REPO, "private": False,
            "description": "Raiz do heverus.github.io: assetlinks dos TWAs e atalho para os apps"})
        print("repo criado" if code == 201 else f"erro: {code} {r.get('message')}")
        if code != 201:
            return 3

    subprocess.run(["git", "-C", SITE, "add", "-A"])
    subprocess.run(["git", "-C", SITE, "-c", "user.name=Heverus", "-c", "user.email=hcp001@gmail.com",
                    "commit", "-q", "-m", "assetlinks: " + (pacote or "atualização")], capture_output=True)
    auth = base64.b64encode(f"x-access-token:{tk}".encode()).decode()
    subprocess.run(["git", "-C", SITE, "remote", "remove", "origin"], capture_output=True)
    subprocess.run(["git", "-C", SITE, "remote", "add", "origin", f"https://github.com/{login}/{REPO}.git"], check=True)
    p = subprocess.run(["git", "-C", SITE, "-c", f"http.extraHeader=Authorization: Basic {auth}",
                        "push", "-u", "origin", "main", "--force"], capture_output=True, text=True)
    print("push:", "ok" if p.returncode == 0 else "falhou")
    if p.returncode:
        print((p.stdout + p.stderr).replace(tk, "***")[-400:]); return 4

    code, pg = api(f"/repos/{login}/{REPO}/pages", tk)
    if code == 404:
        api(f"/repos/{login}/{REPO}/pages", tk, "POST", {"source": {"branch": "main", "path": "/"}})
    for _ in range(18):
        code, pg = api(f"/repos/{login}/{REPO}/pages", tk)
        if code == 200 and pg.get("status") == "built":
            break
        time.sleep(10)
    print("raiz: https://heverus.github.io/ | status:", (pg or {}).get("status"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
