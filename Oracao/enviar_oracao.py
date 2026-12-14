# =====================================================================
# 📖 ENVIO AUTOMÁTICO DE ORAÇÃO (Click To Pray -> WhatsApp Web)
# =====================================================================
# O que este script faz:
# 1. Acessa o portal oficial "Click To Pray" (https://clicktopray.org/)
#    por meio de um navegador controlado pelo Playwright.
# 2. Abre o cartão do período do dia ("manha", "tarde" ou "noite").
# 3. Captura o texto da oração, filtrando elementos desnecessários.
# 4. Gera uma página HTML estilizada em memória e tira um print (.png).
# 5. Abre o WhatsApp Web (sessão salva em ./sessao_zap, sem repetir QR),
#    localiza o grupo configurado, anexa a imagem e envia com legenda.
#
# Pré-requisitos:
#   pip install playwright
#   playwright install chromium
#
# Uso:
#   python enviar_oracao.py manha
#   python enviar_oracao.py tarde
#   python enviar_oracao.py noite
#   (sem argumento -> assume "manha")
#
# Modo de teste (NÃO abre o WhatsApp, só gera a imagem para conferência):
#   python enviar_oracao.py manha --teste
#
# Observação: na 1ª execução do envio real, escaneie o QR Code do WhatsApp
# Web. A sessão fica salva e as próximas execuções não pedem o QR novamente.
# =====================================================================

import sys
import os
from datetime import datetime

from playwright.sync_api import sync_playwright, TimeoutError as PwTimeout, Error as PwError

# =====================================================================
# ⚙️ CONFIGURAÇÃO DO USUÁRIO
# =====================================================================
NOME_GRUPO = "teste orações"   # Nome EXATO do grupo no WhatsApp

PASTA = os.path.dirname(os.path.abspath(__file__))
SESSAO_DIR = os.path.join(PASTA, "sessao_zap")

URL_ORACAO = "https://clicktopray.org/"
URL_WHATSAPP = "https://web.whatsapp.com/"

# Tempos limite (ms)
TIMEOUT_PADRAO = 60_000           # etapas normais (site Click To Pray)
TIMEOUT_WHATSAPP = 90_000         # etapas DENTRO do WhatsApp (lento às vezes)
TIMEOUT_WHATSAPP_LOGIN = 180_000  # carregar a interface / escanear QR na 1ª vez

# Idioma forçado no navegador do Playwright. Sem isso, o site abre em INGLÊS
# (a sessão limpa do Playwright não tem o cookie de idioma do seu navegador
# habitual). Com o locale pt-BR, os cartões aparecem como "Com Jesus pela...".
LOCALE_PT = "pt-BR"
ACCEPT_LANGUAGE_PT = "pt-BR,pt;q=0.9,en;q=0.3"

# Configurações visuais e de mapeamento para cada período
# "hora_envio" = horário EXATO em que a imagem deve ser enviada (HH:MM).
# A tarefa agendada começa alguns minutos antes para dar tempo de o WhatsApp
# sincronizar; o script prepara tudo e só clica em ENVIAR nesse horário.
CONFIG_PERIODOS = {
    "manha": {
        "cartao": "Com Jesus pela manhã",
        "titulo_header": "Oração da Manhã",
        "hora_envio": "06:00",
        "cor_fundo": "linear-gradient(135deg, #fdfbfb 0%, #ebedee 100%)",
        "cor_destaque": "#d97706",
        "icone": "🌅",
    },
    "tarde": {
        "cartao": "Com Jesus à tarde",
        "titulo_header": "Oração da Tarde",
        "hora_envio": "12:00",
        "cor_fundo": "linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)",
        "cor_destaque": "#2563eb",
        "icone": "☕",
    },
    "noite": {
        "cartao": "Com Jesus à noite",
        "titulo_header": "Oração da Noite",
        "hora_envio": "18:00",
        "cor_fundo": "linear-gradient(135deg, #e0eafc 0%, #cfdef3 100%)",
        "cor_destaque": "#4f46e5",
        "icone": "🌙",
    },
}


# Pasta onde os cartões prontos do DIA ficam salvos. A fase de PREPARAÇÃO
# (--preparar, 1x de madrugada) gera as 3 imagens aqui; a fase de ENVIO
# (nos horários) apenas lê a imagem pronta — sem acessar o site de novo.
PASTA_PRONTAS = os.path.join(PASTA, "prontas")


def caminho_imagem_pronta(periodo: str) -> str:
    """Caminho do cartão pronto do período, dentro de PASTA_PRONTAS."""
    return os.path.join(PASTA_PRONTAS, f"oracao_{periodo}.png")


ARQUIVO_LOG = os.path.join(PASTA, "enviar_oracao.log")


def log(msg: str):
    """Imprime no console E grava em arquivo (útil p/ execuções agendadas)."""
    linha = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    try:
        print(linha, flush=True)
    except UnicodeEncodeError:
        print(linha.encode("ascii", "replace").decode("ascii"), flush=True)
    try:
        with open(ARQUIVO_LOG, "a", encoding="utf-8") as f:
            f.write(linha + "\n")
    except OSError:
        pass


def fechar_navegadores_sessao():
    """
    Encerra qualquer Chromium que já esteja usando a pasta de sessão
    (SESSAO_DIR). Sem isso, abrir uma 2ª instância da mesma sessão falha com
    'Target page/context/browser has been closed' (conflito de sessão).
    """
    import subprocess
    import time as _t
    marcador = os.path.basename(SESSAO_DIR)  # ex.: "sessao_zap"
    try:
        saida = subprocess.run(
            ["wmic", "process", "where", "name='chrome.exe'",
             "get", "ProcessId,CommandLine", "/format:csv"],
            capture_output=True, text=True, timeout=15,
        ).stdout
    except Exception:
        return

    pids = []
    for linha in saida.splitlines():
        if marcador in linha:
            pid = linha.strip().split(",")[-1].strip()
            if pid.isdigit():
                pids.append(pid)

    for pid in pids:
        try:
            subprocess.run(["taskkill", "/F", "/PID", pid],
                           capture_output=True, timeout=10)
        except Exception:
            pass
    if pids:
        log(f"Encerrado(s) {len(pids)} navegador(es) antigo(s) da sessão.")
        _t.sleep(2)  # tempo para liberar o lock da pasta de sessão


# =====================================================================
# 🎨 GERAÇÃO DO CARTÃO EM IMAGEM
# =====================================================================
def gerar_imagem_bonita(context, periodo: str, texto_oracao: str,
                        pasta_destino: str = None) -> str:
    cfg = CONFIG_PERIODOS[periodo]
    data_hoje = datetime.now().strftime("%d/%m/%Y")
    # Por padrão salva na PASTA do projeto; se pasta_destino for dado (fase de
    # preparação), salva lá (ex.: PASTA_PRONTAS).
    destino = pasta_destino or PASTA

    paragrafos = "".join(
        f"<p>{linha.strip()}</p>"
        for linha in texto_oracao.split("\n")
        if linha.strip()
    ) or "<p><em>Oração indisponível no momento.</em></p>"

    html_cartao = f"""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,600;1,400&family=Plus+Jakarta+Sans:wght@500;700&display=swap');
            body {{
                margin: 0;
                padding: 40px;
                background: {cfg['cor_fundo']};
                font-family: 'Lora', Georgia, serif;
                width: 800px;
                box-sizing: border-box;
            }}
            .card {{
                background: #ffffff;
                border-radius: 24px;
                padding: 50px;
                box-shadow: 0 20px 40px rgba(0,0,0,0.08);
                border-top: 8px solid {cfg['cor_destaque']};
            }}
            .header {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                font-family: 'Plus Jakarta Sans', sans-serif;
                color: {cfg['cor_destaque']};
                font-weight: 700;
                font-size: 21px;
                text-transform: uppercase;
                letter-spacing: 1.5px;
                margin-bottom: 12px;
            }}
            .titulo {{
                font-family: 'Plus Jakarta Sans', sans-serif;
                font-size: 38px;
                font-weight: 700;
                color: #1e293b;
                margin: 0 0 28px 0;
                padding-bottom: 20px;
                border-bottom: 1px solid #e2e8f0;
            }}
            .conteudo p {{
                font-size: 27.5px;
                line-height: 1.65;
                color: #334155;
                margin-bottom: 20px;
                text-align: left;
            }}
            .footer {{
                margin-top: 35px;
                padding-top: 18px;
                border-top: 1px solid #e2e8f0;
                font-family: 'Plus Jakarta Sans', sans-serif;
                font-size: 17px;
                color: #64748b;
                display: flex;
                justify-content: space-between;
            }}
        </style>
    </head>
    <body>
        <div class="card">
            <div class="header">
                <span>{cfg['icone']} {cfg['titulo_header']}</span>
                <span>{data_hoje}</span>
            </div>
            <h1 class="titulo">{cfg['cartao']}</h1>
            <div class="conteudo">
                {paragrafos}
            </div>
            <div class="footer">
                <span>Click To Pray • Rede Mundial de Oração do Papa</span>
                <span>🙏 Amém</span>
            </div>
        </div>
    </body>
    </html>
    """

    page_card = context.new_page()
    # Define o tamanho só para a renderização do cartão. Com no_viewport no
    # contexto, set_viewport_size pode falhar; por isso envolvemos em try.
    try:
        page_card.set_viewport_size({"width": 800, "height": 1000})
    except PwError:
        pass
    page_card.set_content(html_cartao, wait_until="networkidle")
    # pequena espera para as fontes externas aplicarem
    page_card.wait_for_timeout(1500)

    # Escolhe um caminho de saída livre. Se o PNG anterior estiver travado
    # (ex.: aberto no visualizador de imagens do Windows), a escrita falha com
    # "[Errno 22] Invalid argument"; nesse caso, usamos um nome com timestamp.
    os.makedirs(destino, exist_ok=True)
    caminho_imagem = os.path.join(destino, f"oracao_{periodo}.png")
    if os.path.exists(caminho_imagem):
        try:
            os.remove(caminho_imagem)
        except OSError:
            caminho_imagem = os.path.join(
                destino, f"oracao_{periodo}_{datetime.now():%H%M%S}.png"
            )

    page_card.locator(".card").screenshot(path=caminho_imagem)
    page_card.close()
    log(f"Imagem gerada: {caminho_imagem}")
    return caminho_imagem


# =====================================================================
# 🙏 CAPTURA DO TEXTO DA ORAÇÃO
# =====================================================================
def capturar_oracao(page, cfg: dict) -> str:
    log(f"Acessando {URL_ORACAO} ...")
    # "load" é mais confiável aqui: o conteúdo (React) só fica pronto após o load.
    page.goto(URL_ORACAO, wait_until="load", timeout=TIMEOUT_PADRAO)

    log(f"Abrindo cartão: {cfg['cartao']} ...")
    # Os cartões ficam em <li> de um carrossel (Material-UI). O Playwright pode
    # considerá-los "não visíveis" (overflow do carrossel), por isso esperamos
    # o estado "attached" (presente no DOM) e não "visible".
    cartao = page.locator("li.MuiListItem-root", has_text=cfg["cartao"]).first
    cartao.wait_for(state="attached", timeout=TIMEOUT_PADRAO)
    try:
        cartao.click(timeout=8000)
    except PwError:
        # fallback: clique via JS (funciona mesmo em elemento de carrossel)
        cartao.evaluate("el => { el.scrollIntoView(); el.click(); }")

    # O texto da oração aparece num container com classe de CSS Modules
    # (prefixo "styles_content" estável; o hash final muda entre builds).
    container = page.locator('div[class*="styles_content"]').last
    container.wait_for(state="attached", timeout=TIMEOUT_PADRAO)
    page.wait_for_timeout(1500)  # deixa o conteúdo assentar

    linhas_brutas = container.inner_text().split("\n")
    ignorar = {
        "oração da manhã", "oração da tarde", "oração da noite",
        cfg["cartao"].lower(), "ámen", "amém", "amen", "×", "x",
    }

    linhas_filtradas = []
    for linha in linhas_brutas:
        texto = linha.strip()
        if texto and texto.lower() not in ignorar:
            linhas_filtradas.append(texto)

    texto = "\n".join(linhas_filtradas).strip()
    if not texto:
        raise RuntimeError("Não foi possível capturar o texto da oração "
                           "(o site pode ter mudado de layout).")
    log("Texto da oração capturado com sucesso.")
    return texto


# =====================================================================
# 📲 ENVIO PELO WHATSAPP WEB
# =====================================================================
def _imagem_para_clipboard(caminho: str):
    """
    Coloca a imagem na área de transferência do Windows (formato DIB) usando a
    API nativa via ctypes. É quase instantâneo (~0,1s), ao contrário do método
    antigo com PowerShell (que carregava assemblies do .NET e levava ~10s ou
    mais, às vezes estourando o timeout).
    """
    import io
    import ctypes
    from ctypes import wintypes
    from PIL import Image

    img = Image.open(caminho).convert("RGB")
    buf = io.BytesIO()
    img.save(buf, "BMP")
    dados = buf.getvalue()[14:]  # DIB = BMP sem os 14 bytes do file header
    buf.close()

    CF_DIB = 8
    GMEM_MOVEABLE = 0x0002
    k32 = ctypes.windll.kernel32
    u32 = ctypes.windll.user32

    k32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    k32.GlobalAlloc.restype = wintypes.HGLOBAL
    k32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    k32.GlobalLock.restype = wintypes.LPVOID
    k32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    u32.OpenClipboard.argtypes = [wintypes.HWND]
    u32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    u32.SetClipboardData.restype = wintypes.HANDLE

    h = k32.GlobalAlloc(GMEM_MOVEABLE, len(dados))
    ptr = k32.GlobalLock(h)
    ctypes.memmove(ptr, dados, len(dados))
    k32.GlobalUnlock(h)

    if not u32.OpenClipboard(None):
        raise RuntimeError("Não foi possível acessar a área de transferência.")
    try:
        u32.EmptyClipboard()
        u32.SetClipboardData(CF_DIB, h)
    finally:
        u32.CloseClipboard()


def _esperar_hora_envio(cfg: dict, page):
    """
    Aguarda até o horário EXATO de envio (cfg['hora_envio'], formato HH:MM).
    A tarefa começa alguns minutos antes (para o WhatsApp sincronizar); aqui
    seguramos o envio até a hora certa. Enquanto espera, mantém a página
    "viva" com pequenas interações para o preview não expirar.
    Se o horário já passou (ex.: execução manual), envia imediatamente.
    """
    hora_str = cfg.get("hora_envio")
    if not hora_str:
        return
    try:
        hh, mm = map(int, hora_str.split(":"))
    except ValueError:
        return

    agora = datetime.now()
    alvo = agora.replace(hour=hh, minute=mm, second=0, microsecond=0)
    espera = (alvo - agora).total_seconds()

    if espera <= 0:
        log(f"Horário de envio ({hora_str}) já passou — enviando agora.")
        return
    if espera > 30 * 60:
        # muito longe (mais de 30 min): algo estranho, não segura tanto
        log(f"Horário de envio muito distante ({espera/60:.0f} min) — "
            f"enviando agora para não travar.")
        return

    log(f"Preparado. Aguardando o horário de envio ({hora_str}) — "
        f"{espera:.0f}s ...")
    # espera em blocos de 20s, "cutucando" a página para manter a sessão ativa
    while True:
        restante = (alvo - datetime.now()).total_seconds()
        if restante <= 0:
            break
        page.wait_for_timeout(min(restante, 20) * 1000)
        try:
            page.mouse.move(5, 5)  # micro-interação p/ não ociar
        except Exception:
            pass
    log(f"Horário {hora_str} atingido.")


def _anexar_como_foto(page, caminho_img: str) -> bool:
    """
    Anexa a imagem pela via "Fotos e vídeos" do WhatsApp (clipe 📎 -> Fotos e
    vídeos), usando diretamente o <input type="file"> correspondente. Isso
    envia como FOTO (preview visível na conversa), NÃO como documento, e
    DISPENSA o clipboard do Windows — eliminando a maior fonte de falhas
    (timeout do clipboard / "Não foi possível acessar a área de transferência").

    Para quem recebe, o resultado é idêntico ao Ctrl+V: a oração aparece como
    imagem já visível, sem precisar baixar arquivo.

    Retorna True se o preview da imagem apareceu; False se falhou (aí o
    chamador cai no fallback via Ctrl+V).

    Estratégia:
      1. Abre o menu de anexos (clipe) para que os <input type="file"> sejam
         renderizados no DOM.
      2. Procura o input de MÍDIA (aceita image/*, video/*) — NÃO o de
         documento (que aceita "*" ou todos os tipos). Faz set_input_files
         diretamente nele, o que não abre o diálogo nativo do Windows.
    """
    try:
        # 1) Abre o menu de anexos (clipe). O aria-label varia entre versões.
        clipe = page.locator(
            '[aria-label="Anexar"], [title="Anexar"], '
            '[aria-label*="Anexar"], [data-icon="plus-rounded"], '
            '[data-icon="clip"], [data-icon="attach-menu-plus"]'
        ).first
        if clipe.count() and clipe.is_visible():
            try:
                clipe.click(timeout=5000)
                page.wait_for_timeout(800)
            except PwError:
                pass

        # 2) Localiza o input de mídia (fotos e vídeos). O WhatsApp tem dois
        #    inputs: um que aceita image/* e video/* (mídia) e outro para
        #    documentos. Preferimos o de mídia para enviar como FOTO.
        inputs = page.locator('input[type="file"]')
        total = inputs.count()
        alvo = None
        for i in range(total):
            inp = inputs.nth(i)
            accept = (inp.get_attribute("accept") or "").lower()
            if "image" in accept or "video" in accept:
                alvo = inp
                break
        # Se não achou um input de mídia explícito, usa o primeiro input de
        # arquivo disponível (melhor que nada; costuma ser o de mídia).
        if alvo is None and total > 0:
            alvo = inputs.first

        if alvo is None:
            log("   anexo como foto: nenhum input de arquivo encontrado.")
            return False

        alvo.set_input_files(caminho_img)

        # 3) Confirma que o preview da imagem apareceu.
        try:
            page.wait_for_selector('img[src^="blob:"]', timeout=15_000)
            return True
        except PwError:
            log("   anexo como foto: preview não apareceu após enviar o arquivo.")
            return False
    except PwError as e:
        log(f"   anexo como foto falhou: {e}")
        return False
    except Exception as e:
        log(f"   anexo como foto falhou (inesperado): {e}")
        return False


def _fechar_popups(page):
    """
    Fecha pop-ups/avisos sobrepostos do WhatsApp (div#wa-popovers-bucket e
    diálogos), que ficam SOBRE a tela e interceptam cliques. Tenta botões de
    fechar/dispensar conhecidos e, por fim, a tecla Escape.
    """
    seletores = [
        '#wa-popovers-bucket button',
        '[aria-label="Fechar"]',
        '[aria-label="Close"]',
        'div[role="dialog"] [aria-label="Fechar"]',
        'button:has-text("Agora não")',
        'button:has-text("Continuar no navegador")',
        'button:has-text("Dispensar")',
        'button:has-text("OK")',
    ]
    for sel in seletores:
        try:
            el = page.locator(sel).first
            if el.count() and el.is_visible():
                el.click(timeout=3000)
                page.wait_for_timeout(500)
        except Exception:
            pass
    # Escape costuma fechar qualquer overlay restante
    try:
        page.keyboard.press("Escape")
        page.wait_for_timeout(500)
    except Exception:
        pass


def enviar_whatsapp(page, cfg: dict, caminho_img: str):
    log("Abrindo WhatsApp Web ...")
    page.goto(URL_WHATSAPP, wait_until="domcontentloaded")

    # Aguarda o login (QR na 1ª vez). A lista de conversas (#pane-side) só
    # aparece quando a interface está pronta e logada.
    log("Aguardando login do WhatsApp (escaneie o QR na 1ª vez) ...")
    page.locator("#pane-side").wait_for(state="visible",
                                        timeout=TIMEOUT_WHATSAPP_LOGIN)
    log("WhatsApp logado.")

    # Ao abrir, o WhatsApp SINCRONIZA as mensagens ("Carregando/Sincronizando
    # mensagens..."), o que deixa a interface lenta. Esperamos esse aviso sumir
    # (quando existir) antes de interagir, para não agir com a UI ainda travada.
    log("Aguardando sincronização das mensagens ...")
    for _ in range(40):  # até ~40s
        corpo = page.locator("body").inner_text().lower()
        if ("sincronizando" not in corpo and "carregando suas conversas"
                not in corpo and "loading" not in corpo):
            break
        page.wait_for_timeout(1000)
    page.wait_for_timeout(3000)  # folga extra após sincronizar

    # Fecha pop-ups/avisos que o WhatsApp às vezes mostra ao abrir (ex.:
    # "Baixar o app", novidades). Eles ficam num <div id="wa-popovers-bucket">
    # SOBRE a tela e INTERCEPTAM cliques — foi o que travou o envio das 06:00.
    _fechar_popups(page)

    log(f"Procurando o grupo: {NOME_GRUPO} ...")
    caixa_busca = page.locator('[aria-label*="Pesquisar"]').first
    caixa_busca.wait_for(state="visible", timeout=TIMEOUT_WHATSAPP)
    caixa_busca.click()
    caixa_busca.fill(NOME_GRUPO)
    page.wait_for_timeout(2500)
    _fechar_popups(page)

    # Clica no resultado do grupo na lista (por texto; o atributo title mudou)
    resultado = page.locator(f'span:has-text("{NOME_GRUPO}")').first
    resultado.wait_for(state="visible", timeout=TIMEOUT_WHATSAPP)
    try:
        resultado.click(timeout=10_000)
    except PwError:
        # se um overlay interceptar, fecha pop-ups e tenta clique forçado
        _fechar_popups(page)
        resultado.click(force=True)

    # Espera a CONVERSA carregar de verdade: a caixa de mensagem (rodapé) só
    # fica pronta quando o grupo terminou de abrir. Isso evita colar cedo
    # demais enquanto o WhatsApp ainda carrega as mensagens do grupo.
    log("Aguardando a conversa do grupo carregar ...")
    caixa_msg = page.locator('footer div[contenteditable="true"]').first
    if caixa_msg.count() == 0:
        caixa_msg = page.locator(
            'div[contenteditable="true"][aria-label*="mensagem"]'
        ).first
    caixa_msg.wait_for(state="visible", timeout=TIMEOUT_WHATSAPP)
    page.wait_for_timeout(3000)  # folga para o grupo terminar de renderizar

    # ------------------------------------------------------------------
    # Anexa a imagem como FOTO via Ctrl+V na CAIXA DE MENSAGEM.
    #
    # Por que Ctrl+V e NÃO o input de arquivo "Fotos e vídeos": o WhatsApp tem
    # vários <input type="file"> ocultos e um deles é o do CRIADOR DE
    # FIGURINHAS. Anexar por arquivo às vezes cai nesse input errado e a imagem
    # chega como FIGURINHA (minúscula, ilegível). O Ctrl+V na caixa de mensagem
    # SEMPRE abre a tela de preview de FOTO correta, em tamanho legível.
    #
    # Com RETRY: se o preview não aparecer (interface lenta pela sincronização),
    # tenta colar de novo, até 4 vezes.
    # ------------------------------------------------------------------
    log("Colando a imagem na conversa (Ctrl+V — como FOTO) ...")
    _imagem_para_clipboard(caminho_img)

    preview_ok = False
    for tentativa in range(1, 5):
        caixa_msg.click()
        page.wait_for_timeout(1000)
        page.keyboard.press("Control+V")
        try:
            page.wait_for_selector('img[src^="blob:"]', timeout=12_000)
            preview_ok = True
            break
        except PwError:
            log(f"   preview não apareceu (tentativa {tentativa}/4), repetindo...")
            _imagem_para_clipboard(caminho_img)
            page.wait_for_timeout(1500)

    if not preview_ok:
        raise RuntimeError("Não foi possível colar a imagem no preview "
                           "(WhatsApp lento/sincronizando).")
    page.wait_for_timeout(2000)

    # SEM LEGENDA: a imagem já traz título, data e "Click To Pray" no rodapé,
    # então uma legenda de texto é redundante. Além disso, escrever a legenda
    # dependia de um campo cujo seletor variava entre versões do WhatsApp e
    # chegou a travar o envio por 90s. Removida de propósito — mais rápido e
    # mais estável.

    # Imagem colada no preview. Agora AGUARDA até o horário exato de envio,
    # para a mensagem sair pontualmente, mesmo que a tarefa tenha começado
    # alguns minutos antes para dar tempo de sincronizar.
    _esperar_hora_envio(cfg, page)

    # Envia CLICANDO no botão real da tela de preview, cujo aria-label é
    # "Enviar 1 item selecionado". (O ícone data-icon="send" não existe mais e
    # o Enter não disparava de forma confiável; o clique neste botão SIM.)
    log("Enviando ...")

    # Clica em Enviar UMA ÚNICA VEZ e confirma pelo DOM que a mensagem saiu.
    #
    # A estratégia é:
    #   1) Clicar em ENVIAR só UMA vez. NUNCA reenviar — reenviar duplicaria a
    #      imagem no grupo.
    #   2) Confirmar que surgiu uma mensagem de SAÍDA nova na conversa
    #      (data-icon="tail-out"), o que prova que a imagem foi enviada.

    # Conta as mensagens de SAÍDA na conversa. Diagnóstico do DOM real mostrou
    # que esta versão do WhatsApp NÃO usa a classe 'message-out' nem os ícones
    # 'msg-time/msg-check'. O indicador de mensagem ENVIADA (saída) é o
    # "rabinho" do balão: data-icon="tail-out" (as recebidas usam "tail-in").
    # Contar tail-out é a forma confiável de saber que a imagem virou mensagem.
    def _contar_tail_out() -> int:
        try:
            return page.locator('[data-icon="tail-out"]').count()
        except PwError:
            return 0

    saidas_antes = _contar_tail_out()

    # 1) dispara o envio UMA vez (clique no botão da tela de preview)
    clicou = False
    try:
        botao_enviar = page.locator(
            '[aria-label="Enviar 1 item selecionado"], '
            '[aria-label*="Enviar"][aria-label*="item"], '
            '[aria-label*="Enviar"]'
        ).first
        if botao_enviar.count() and botao_enviar.is_visible():
            botao_enviar.click(timeout=10_000)
            clicou = True
        else:
            page.keyboard.press("Enter")
            clicou = True
    except PwError:
        try:
            page.keyboard.press("Enter")
            clicou = True
        except PwError:
            pass

    if not clicou:
        raise RuntimeError("FALHA NO ENVIO: não foi possível acionar o botão "
                           "de enviar (nem o botão nem o Enter funcionaram).")

    # 2) confirma que a imagem virou MENSAGEM de saída na conversa: o número de
    #    "rabinhos" de saída (tail-out) tem que AUMENTAR. Diagnóstico do DOM
    #    confirmou que tail-out é o indicador de mensagem enviada nesta versão.
    entrou_na_conversa = False
    for _ in range(30):  # até ~30s
        if _contar_tail_out() > saidas_antes:
            entrou_na_conversa = True
            break
        page.wait_for_timeout(1000)

    if not entrou_na_conversa:
        raise RuntimeError("FALHA NO ENVIO: nenhuma mensagem de saída nova "
                           "apareceu na conversa após clicar em enviar — o "
                           "clique provavelmente não foi registrado.")

    # 3) O balão de saída apareceu = a imagem foi enviada ao grupo. Damos uma
    #    folga para o upload da mídia concluir (a miniatura pode subir alguns
    #    segundos depois) antes de fechar o navegador.
    log(f"Imagem enviada ao grupo '{NOME_GRUPO}'! (balão de saída confirmado)")
    page.wait_for_timeout(8000)


# =====================================================================
# 🚀 ORQUESTRAÇÃO
# =====================================================================
# A automação agora é dividida em DUAS FASES, para ficar mais rápida e robusta:
#
#   FASE 1 — PREPARAÇÃO (1x por dia, de madrugada):
#       python enviar_oracao.py --preparar
#     Raspa as 3 orações do dia (manhã/tarde/noite), gera os 3 cartões e salva
#     em PASTA_PRONTAS. Faz o trabalho pesado (abrir o site) UMA vez só.
#
#   FASE 2 — ENVIO (nos horários 06/12/18h):
#       python enviar_oracao.py manha
#     NÃO acessa o site: apenas pega o cartão JÁ PRONTO da PASTA_PRONTAS e
#     envia pelo WhatsApp. Rápido e sem depender do Click To Pray no horário.
#     Se o cartão pronto não existir (ex.: a preparação falhou), faz um
#     fallback: raspa e gera na hora, para não deixar de enviar.
#
# Modos auxiliares:
#   python enviar_oracao.py manha --teste     -> só gera/mostra a imagem
#   python enviar_oracao.py manha --completo   -> raspa + gera + envia (antigo)
# =====================================================================

def _abrir_contexto(p):
    """Abre o contexto persistente do Chromium com as flags padrão."""
    context = p.chromium.launch_persistent_context(
        user_data_dir=SESSAO_DIR,
        headless=False,
        args=[
            "--start-maximized",
            "--hide-crash-restore-bubble",
            "--disable-session-crashed-bubble",
            "--no-first-run",
            "--disable-infobars",
        ],
        ignore_default_args=["--enable-automation"],
        no_viewport=True,
        locale=LOCALE_PT,
        extra_http_headers={"Accept-Language": ACCEPT_LANGUAGE_PT},
    )
    context.set_default_timeout(TIMEOUT_PADRAO)
    return context


def preparar_oracoes():
    """
    FASE 1: busca as 3 orações do dia (via API JSON do Click To Pray) e gera os
    cartões com Pillow em PASTA_PRONTAS. NÃO usa navegador nem tela — é só uma
    requisição HTTP + desenho da imagem, então roda 100% em segundo plano
    (mesmo com a tela bloqueada/suspensa). Não envia nada.
    """
    log("=== PREPARAÇÃO (API + Pillow, sem navegador): gerando os cartões ===")
    try:
        from oracao_api_pillow import preparar_com_espera
    except Exception as e:
        log(f"ERRO: não consegui importar oracao_api_pillow: {e}")
        sys.exit(1)

    try:
        # Tenta agora; se o site ainda não atualizou (menos de 3 períodos
        # publicados), espera 30 min e tenta de novo, até 6h.
        sucesso, falhou = preparar_com_espera(
            PASTA_PRONTAS, logger=log, intervalo_min=30, max_horas=6)
    except Exception as e:
        log(f"ERRO ao buscar/gerar as orações pela API: {e}")
        sys.exit(1)

    log(f"=== PREPARAÇÃO concluída. OK: {sucesso or '-'} | "
        f"FALHOU: {falhou or '-'} ===")
    # Falha só se NENHUM cartão foi gerado (pelo menos 1 já permite enviar algo)
    if not sucesso:
        sys.exit(1)


def executar_automacao(periodo: str, modo_teste: bool = False,
                       modo_completo: bool = False):
    """
    FASE 2 (envio) ou modos auxiliares.

    - modo_teste:    só gera a imagem (raspando) e abre para conferência.
    - modo_completo: raspa + gera + envia na hora (comportamento antigo).
    - padrão:        usa o cartão PRONTO da PASTA_PRONTAS e só envia; se não
                     existir, faz fallback raspando/gerando na hora.
    """
    if periodo not in CONFIG_PERIODOS:
        log(f"Período inválido: '{periodo}'. Use: manha, tarde ou noite. "
            f"Assumindo 'manha'.")
        periodo = "manha"

    cfg = CONFIG_PERIODOS[periodo]
    context = None

    if modo_teste:
        log("MODO TESTE ativado: a imagem será gerada, mas o WhatsApp "
            "NÃO será aberto nem haverá envio.")

    fechar_navegadores_sessao()

    with sync_playwright() as p:
        try:
            context = _abrir_contexto(p)
            page = context.pages[0] if context.pages else context.new_page()

            if modo_teste:
                # modo teste: sempre raspa/gera para conferência visual
                texto = capturar_oracao(page, cfg)
                caminho_img = gerar_imagem_bonita(context, periodo, texto)
                log(f"MODO TESTE concluído. Confira a imagem em: {caminho_img}")
                try:
                    os.startfile(caminho_img)
                except Exception:
                    pass
                return

            # ENVIO: decide de onde vem a imagem.
            caminho_pronto = caminho_imagem_pronta(periodo)
            if (not modo_completo) and os.path.exists(caminho_pronto):
                # Fase 2 normal: usa o cartão já preparado (não acessa o site).
                log(f"Usando cartão PRONTO: {caminho_pronto}")
                caminho_img = caminho_pronto
            else:
                # modo --completo, OU o cartão pronto não existe (fallback).
                if modo_completo:
                    log("MODO COMPLETO: raspando e gerando na hora.")
                else:
                    log("Cartão pronto NÃO encontrado — fallback: raspando e "
                        "gerando na hora.")
                texto = capturar_oracao(page, cfg)
                caminho_img = gerar_imagem_bonita(context, periodo, texto)

            enviar_whatsapp(page, cfg, caminho_img)

        except PwTimeout as e:
            log(f"ERRO: tempo esgotado esperando um elemento. "
                f"O site ou o WhatsApp pode ter mudado/demorado. Detalhe: {e}")
            sys.exit(1)
        except PwError as e:
            log(f"ERRO do navegador/Playwright: {e}")
            sys.exit(1)
        except Exception as e:
            log(f"ERRO inesperado: {e}")
            sys.exit(1)
        finally:
            if context is not None:
                context.close()
                log("Navegador encerrado.")


if __name__ == "__main__":
    args = [a.lower() for a in sys.argv[1:]]

    # FASE 1: preparação dos 3 cartões (não envia)
    if "--preparar" in args:
        preparar_oracoes()
        sys.exit(0)

    modo_teste = "--teste" in args
    modo_completo = "--completo" in args
    # primeiro argumento que não é flag (não começa com "-") é o período
    periodo_arg = next((a for a in args if not a.startswith("-")), "manha")
    executar_automacao(periodo_arg, modo_teste=modo_teste,
                       modo_completo=modo_completo)
