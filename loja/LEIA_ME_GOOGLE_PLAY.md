# Publicar o Bingo da Família no Google Play — passo a passo

> Regras atuais (conferidas em 28/12/2026): taxa única de **US$ 25**; conta pessoal criada depois de
> 13/11/2023 exige **teste fechado com 12 testadores inscritos por 14 dias corridos** antes da produção;
> apps novos precisam de **targetSdk 36** desde 31/08/2026 (o nosso AAB já está em 36); desde set/2026 o
> Android exige desenvolvedor verificado para instalar APK fora da Play no Brasil (o caminho garantido é o
> PWA ou a própria Play).

## Onde está cada coisa

| Item | Caminho / URL |
|---|---|
| App no ar (PWA grátis, instalável hoje) | https://heverus.github.io/bingo/ |
| Repositório do app | https://github.com/Heverus/bingo |
| Política de privacidade (URL para o Console) | https://heverus.github.io/bingo/privacidade.html |
| Pacote Android para a loja (`.aab`, assinado) | `loja/android/bingo-1.0.0.aab` |
| APK para teste no celular (sideload) | `loja/android/bingo-1.0.0.apk` |
| Ícone da loja (512×512) | `loja/icone-512.png` |
| Gráfico de destaque (1024×500) | `loja/grafico-destaque.png` |
| Capturas de celular (1080×1920) | `loja/capturas/01-sortear.png` … `10-sortear-90.png` |
| Textos da ficha (nome, descrições, respostas) | `loja/textos.md` |
| `assetlinks.json` do TWA (obrigatório) | https://heverus.github.io/.well-known/assetlinks.json |
| Configuração do TWA | `loja/android/twa-manifest.json` |
| Regerar o pacote (nova versão) | `bash tools/gerar_aab.sh` |

- **Package ID:** `br.com.heverus.bingo`
- **Versão:** 1.0.0 (versionCode 2)
- **Chave de upload:** `~/YT/segredos/bingo-upload.jks`, alias `bingo` — senha em `~/YT/segredos/bingo-upload.pass`
- **SHA-256 da chave de upload:** `86:EE:C6:AE:9A:FF:1D:1C:BE:D4:87:01:74:C5:08:30:9B:19:1D:14:43:47:34:3A:8D:D3:C0:EB:13:47:EF:01`
  (já publicado no `assetlinks.json` da raiz junto com o Splitit)
- **minSdk 24 / targetSdk 36**

## 1. Conta de desenvolvedor — US$ 25, uma vez
1. https://play.google.com/console logado em `hcp001@gmail.com` → **Ir para o Play Console**.
2. Tipo de conta: **Pessoal** → nome, endereço, telefone → pagar **US$ 25**.
3. Verificação de identidade (documento com foto + selfie). Leva horas a 2 dias.
4. **Atalho:** se você já tem a conta do Splitit em produção, pode publicar o Bingo nela mesma — a taxa
   é da conta, não do app. Nesse caso pule para o passo 2.

## 2. Criar o app — Painel → Criar app
- Nome: `Bingo da Família: sortear` (25/30) · Idioma: Português (Brasil) · Tipo: Aplicativo · Jogo? Não ·
  Gratuito → declarações → **Criar app**.

## 3. Ficha da loja — Crescer › Presença na loja › Ficha principal da loja
- Nome, descrição curta (78/80) e descrição completa: copie de `loja/textos.md`.
- Ícone `loja/icone-512.png` · Gráfico de destaque `loja/grafico-destaque.png`.
- Capturas, nesta ordem: `01-sortear.png`, `03-cartelas.png`, `06-conferir-painel.png`, `07-bingo.png`,
  `10-sortear-90.png`.
- Categoria **Entretenimento** · contato `hcp001@gmail.com` · site `https://heverus.github.io/bingo/` → Salvar.

## 4. Conteúdo do app — Política › Conteúdo do app
- **Política de privacidade:** `https://heverus.github.io/bingo/privacidade.html`
- **Acesso ao app:** “todas as funcionalidades disponíveis sem restrições” (não há login).
- **Anúncios:** Não. **Classificação de conteúdo:** questionário IARC todo **Não** → deve sair **Livre**.
- **Público-alvo:** 13+ · “direcionado a crianças?” Não.
- **Segurança dos dados:** **Nenhum dado coletado** e **nenhum compartilhado**.
- **Funcionalidades financeiras / governo / saúde / namoro:** Não.

## 5. Subir o AAB no teste fechado — Testar e liberar › Teste › Teste fechado
1. **Criar trilha** (nome `beta`).
2. **Criar nova versão** → arraste `loja/android/bingo-1.0.0.aab` · notas: “Primeira versão do Bingo da
   Família.” → **Salvar → Revisar versão → Iniciar lançamento**.
3. **Play App Signing:** aceite (o Google gera a chave de assinatura do app; a nossa vira “chave de upload”).
4. Aba **Testadores**: lista com 12 e-mails → copie o **link de participação** → mande no WhatsApp.
5. Os 12 precisam ficar inscritos **14 dias seguidos** (não precisa abrir o app todo dia, só não sair do teste).

## 6. Depois do primeiro envio: SHA-256 do Google no assetlinks (tela cheia)
1. Console: **Testar e liberar › Configurações › Integridade do app → Chave de assinatura do app** →
   copie o **SHA-256** (o do Google, `XX:XX:…`).
2. Rode (ou mande a linha para mim):
   ```bash
   python3 publicar_raiz.py --pacote br.com.heverus.bingo --fingerprint "AA:BB:…"
   ```
   Sem isso o app funciona, mas abre com a barra do Chrome.

## 7. Após 14 dias → Produção
- Teste fechado → **Solicitar acesso à produção** → responda: o teste validou a geração das cartelas de 75
  e 90 bolas, o sorteio sem repetição, a conferência por padrão e o uso offline em festas reais; metas —
  manter 12+ testadores, ouvir relatos de uso e corrigir antes de abrir ao público.
- Aprovado → **Testar e liberar › Produção → Criar nova versão** → mesmo `bingo-1.0.0.aab` → **Iniciar
  lançamento** → revisão do Google (horas a poucos dias) → app no ar em
  `https://play.google.com/store/apps/details?id=br.com.heverus.bingo`.

## Alternativas gratuitas para instalar hoje
1. **PWA (zero custo, ativa agora):** abra https://heverus.github.io/bingo/ no Chrome do Android →
   menu ⋮ → **Instalar aplicativo**. Vira ícone, abre em tela cheia e funciona 100% offline.
2. **APK direto:** `loja/android/bingo-1.0.0.apk` (pode esbarrar na verificação de desenvolvedor do Android
   de 2026; por isso o PWA é o caminho garantido até o app estar na Play).

## Custos

| Item | Custo |
|---|---|
| Hospedagem (GitHub Pages) | R$ 0 |
| Sorteio, cartelas, OCR-free, geração de PDF (no aparelho) | R$ 0 |
| Conta de desenvolvedor Google Play | **US$ 25, uma vez** (se ainda não tiver) |

## Regerar o pacote numa próxima versão
1. Edite `loja/android/twa-manifest.json`: `appVersionName` (ex.: `1.1.0`) e `appVersionCode` (+1).
2. `bash tools/gerar_aab.sh` → novos `.aab`/`.apk` em `loja/android/`.
3. Suba o `.aab` novo no Console (o versionCode não pode repetir).
4. Mudou o site? `python3 publicar_github.py --repo bingo` antes.

## Problemas conhecidos
- O `bubblewrap` pede as senhas por prompt; o script passa por `BUBBLEWRAP_KEYSTORE_PASSWORD` /
  `BUBBLEWRAP_KEY_PASSWORD` e usa `tools/pty_auto.py` para os prompts do `update`.
- `assetlinks.json` precisa de `.nojekyll` na raiz do repositório `heverus.github.io` (senão o Jekyll não
  serve a pasta `.well-known`).
- `publicar_raiz.py` é compartilhado entre Splitit e Bingo e vive em `~/Sites/raiz-gh/publicar.py` (uma
  cópia em cada projeto). Cada pacote tem a sua entrada com as suas chaves.
