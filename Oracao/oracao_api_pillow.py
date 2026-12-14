# =====================================================================
# 📖 CAPTURA VIA API + GERAÇÃO COM PILLOW (100% SEM NAVEGADOR)
# =====================================================================
# Protótipo para avaliar a Opção 2:
#   - Pega as orações direto da API JSON do Click To Pray (sem Playwright).
#   - Gera o cartão da oração com Pillow (sem navegador / sem screenshot).
# Assim, a PREPARAÇÃO fica 100% independente de tela (roda bloqueado/suspenso).
#
# Uso:
#   python oracao_api_pillow.py            -> gera os 3 cartões de HOJE
#   python oracao_api_pillow.py 2026-12-13 -> gera os 3 cartões dessa data
#
# As imagens saem em:  C:\Projetos\Oracao\prontas_pillow\
# (pasta separada, para você COMPARAR com as atuais sem sobrescrever nada)
# =====================================================================

import os
import sys
import json
import textwrap
import urllib.request
from datetime import datetime

from PIL import Image, ImageDraw, ImageFont

PASTA = os.path.dirname(os.path.abspath(__file__))
PASTA_SAIDA = os.path.join(PASTA, "prontas_pillow")

API_URL = ("https://api.clicktopray.org/backoffice/prayers"
           "?date_from={d}&date_to={d}&type=mor,aft,eve&per_page=21")

# Mapeia o código do tipo da API para o nosso "período".
CODE_PARA_PERIODO = {"MOR": "manha", "AFT": "tarde", "EVE": "noite"}

# Mesmo esquema visual do cartão HTML atual (cores por período).
CONFIG = {
    "manha": {
        "cartao": "Com Jesus pela manhã",
        "titulo_header": "ORAÇÃO DA MANHÃ",
        "icone": "🌅",
        "cor_fundo": (235, 237, 238),     # cinza-claro suave
        "cor_destaque": (217, 119, 6),    # âmbar (#d97706)
    },
    "tarde": {
        "cartao": "Com Jesus à tarde",
        "titulo_header": "ORAÇÃO DA TARDE",
        "icone": "☕",
        "cor_fundo": (195, 207, 226),     # azul-acinzentado
        "cor_destaque": (37, 99, 235),    # azul (#2563eb)
    },
    "noite": {
        "cartao": "Com Jesus à noite",
        "titulo_header": "ORAÇÃO DA NOITE",
        "icone": "🌙",
        "cor_fundo": (207, 222, 243),     # azul-claro
        "cor_destaque": (79, 70, 229),    # indigo (#4f46e5)
    },
}

F = "C:\\Windows\\Fonts\\"
FONTE_TITULO = F + "segoeuib.ttf"   # Segoe UI Bold (títulos)
FONTE_HEADER = F + "segoeuib.ttf"
FONTE_TEXTO = F + "georgia.ttf"     # Georgia (corpo da oração - serifada)
FONTE_TEXTO_IT = F + "georgiai.ttf" if os.path.exists(F + "georgiai.ttf") else FONTE_TEXTO
FONTE_RODAPE = F + "segoeui.ttf"


def buscar_oracoes(data_str):
    url = API_URL.format(d=data_str)
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json",
        "Accept-Language": "pt-BR,pt;q=0.9",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        dados = json.loads(r.read().decode("utf-8"))

    result = {}
    for item in dados.get("data", []):
        code = (item.get("type") or {}).get("code")
        periodo = CODE_PARA_PERIODO.get(code)
        if not periodo:
            continue
        texto = (item.get("description") or "").strip()
        # ignora dias ainda não publicados (placeholder ".")
        if texto and texto != ".":
            result[periodo] = texto
    return result


def _quebrar(draw, texto, fonte, largura_max):
    """Quebra o texto em linhas que cabem em largura_max (px)."""
    linhas = []
    for paragrafo in texto.split("\n"):
        paragrafo = paragrafo.strip()
        if not paragrafo:
            linhas.append("")  # mantém espaçamento entre parágrafos
            continue
        palavras = paragrafo.split()
        atual = ""
        for p in palavras:
            teste = (atual + " " + p).strip()
            if draw.textlength(teste, font=fonte) <= largura_max:
                atual = teste
            else:
                if atual:
                    linhas.append(atual)
                atual = p
        if atual:
            linhas.append(atual)
    return linhas


def gerar_cartao(periodo, texto_oracao, data_str, pasta_saida=None):
    cfg = CONFIG[periodo]
    try:
        data_fmt = datetime.strptime(data_str, "%Y-%m-%d").strftime("%d/%m/%Y")
    except ValueError:
        data_fmt = data_str

    # ---- dimensões (base 800 de largura, altura dinâmica) ----
    LARGURA = 800
    PAD = 40                 # margem externa
    CARD_PAD = 50            # padding interno do cartão
    larg_texto = LARGURA - 2 * PAD - 2 * CARD_PAD

    f_header = ImageFont.truetype(FONTE_HEADER, 20)
    f_titulo = ImageFont.truetype(FONTE_TITULO, 36)
    f_texto = ImageFont.truetype(FONTE_TEXTO, 25)
    f_rodape = ImageFont.truetype(FONTE_RODAPE, 15)

    # imagem temporária só para medir o texto
    tmp = Image.new("RGB", (10, 10))
    d = ImageDraw.Draw(tmp)
    linhas = _quebrar(d, texto_oracao, f_texto, larg_texto)

    # ---- cálculo de altura ----
    lh_texto = 40            # altura de linha do corpo
    y = PAD + CARD_PAD
    y += 30                  # header
    y += 60                  # título
    y += 25                  # linha divisória + espaço
    altura_texto = max(len(linhas), 1) * lh_texto
    y += altura_texto
    y += 60                  # rodapé
    ALTURA = y + CARD_PAD + PAD

    # ---- desenha ----
    img = Image.new("RGB", (LARGURA, ALTURA), cfg["cor_fundo"])
    draw = ImageDraw.Draw(img)

    # cartão branco com "borda" superior colorida
    cx0, cy0 = PAD, PAD
    cx1, cy1 = LARGURA - PAD, ALTURA - PAD
    draw.rounded_rectangle([cx0, cy0, cx1, cy1], radius=24, fill=(255, 255, 255))
    draw.rounded_rectangle([cx0, cy0, cx1, cy0 + 8], radius=4,
                           fill=cfg["cor_destaque"])

    x = cx0 + CARD_PAD
    y = cy0 + CARD_PAD

    # header: ícone + título do período (esq.) + data (dir.)
    hx = x
    icone = cfg.get("icone")
    if icone:
        try:
            # Segoe UI Emoji (colorido). embedded_color desenha o glifo em cor.
            f_emoji = ImageFont.truetype(F + "seguiemj.ttf", 20)
            draw.text((hx, y - 2), icone, font=f_emoji, embedded_color=True)
            hx += 30
        except Exception:
            pass  # sem emoji: segue só com o texto
    draw.text((hx, y), cfg["titulo_header"], font=f_header,
              fill=cfg["cor_destaque"])
    larg_data = draw.textlength(data_fmt, font=f_header)
    draw.text((cx1 - CARD_PAD - larg_data, y), data_fmt, font=f_header,
              fill=cfg["cor_destaque"])
    y += 42

    # título grande (nome do cartão)
    draw.text((x, y), cfg["cartao"], font=f_titulo, fill=(30, 41, 59))
    y += 52
    draw.line([(x, y), (cx1 - CARD_PAD, y)], fill=(226, 232, 240), width=1)
    y += 22

    # corpo da oração
    for linha in linhas:
        draw.text((x, y), linha, font=f_texto, fill=(51, 65, 85))
        y += lh_texto

    # rodapé
    y = cy1 - CARD_PAD - 22
    draw.line([(x, y), (cx1 - CARD_PAD, y)], fill=(226, 232, 240), width=1)
    y += 14
    rod_esq = "Click To Pray • Rede Mundial de Oração do Papa"
    draw.text((x, y), rod_esq, font=f_rodape, fill=(100, 116, 139))
    rod_dir = "Amém"
    larg_dir = draw.textlength(rod_dir, font=f_rodape)
    draw.text((cx1 - CARD_PAD - larg_dir, y), rod_dir, font=f_rodape,
              fill=(100, 116, 139))

    destino = pasta_saida or PASTA_SAIDA
    os.makedirs(destino, exist_ok=True)
    caminho = os.path.join(destino, f"oracao_{periodo}.png")
    img.save(caminho, "PNG")
    return caminho


def preparar_para(pasta_saida, data_str=None, logger=print):
    """
    Função reutilizável: busca as orações (via API) e gera os 3 cartões (Pillow)
    na 'pasta_saida'. Retorna (lista_ok, lista_falhou). Usada pelo
    enviar_oracao.py na fase de preparação (sem navegador, sem tela).
    """
    data_str = data_str or datetime.now().strftime("%Y-%m-%d")
    logger(f"Buscando orações de {data_str} na API do Click To Pray ...")
    oracoes = buscar_oracoes(data_str)
    ok, falhou = [], []
    for periodo in ("manha", "tarde", "noite"):
        if periodo in oracoes:
            try:
                caminho = gerar_cartao(periodo, oracoes[periodo], data_str,
                                       pasta_saida=pasta_saida)
                logger(f"   [{periodo}] cartão pronto: {caminho}")
                ok.append(periodo)
            except Exception as e:
                logger(f"   [{periodo}] FALHOU ao gerar: {e}")
                falhou.append(periodo)
        else:
            logger(f"   [{periodo}] sem texto publicado na API — pulado.")
            falhou.append(periodo)
    return ok, falhou


def preparar_com_espera(pasta_saida, data_str=None, logger=print,
                        intervalo_min=30, max_horas=6):
    """
    Igual a preparar_para, mas AGUARDA o site atualizar antes de gerar.

    Motivo: de madrugada, o Click To Pray pode ainda NÃO ter publicado as
    orações do dia (a API responde vazio ou com placeholder "."). Em vez de
    gerar cartões incompletos, esta função verifica a API e, se os 3 períodos
    (manhã/tarde/noite) ainda não estiverem disponíveis, ESPERA 'intervalo_min'
    minutos e tenta de novo — repetindo até tudo estar publicado ou até
    estourar 'max_horas'.

    Só considera "atualizado" quando os 3 períodos têm texto real. Se, ao
    estourar o tempo limite, houver pelo menos 1 período disponível, gera o que
    dá (melhor enviar algo do que nada); se não houver nenhum, falha.
    """
    import time as _t
    data_str = data_str or datetime.now().strftime("%Y-%m-%d")
    max_tentativas = max(1, int((max_horas * 60) / intervalo_min))

    for tentativa in range(1, max_tentativas + 1):
        logger(f"[{tentativa}/{max_tentativas}] Verificando a API para "
               f"{data_str} ...")
        try:
            oracoes = buscar_oracoes(data_str)
        except Exception as e:
            oracoes = {}
            logger(f"   erro ao consultar a API: {e}")

        disponiveis = [p for p in ("manha", "tarde", "noite") if p in oracoes]
        logger(f"   períodos já publicados: {disponiveis or 'nenhum'}")

        if len(disponiveis) == 3:
            logger("   Semana/dia ATUALIZADO (3 períodos). Gerando cartões.")
            return preparar_para(pasta_saida, data_str, logger)

        if tentativa < max_tentativas:
            logger(f"   Ainda não atualizou tudo. Aguardando {intervalo_min} "
                   f"min e tentando de novo ...")
            _t.sleep(intervalo_min * 60)
        else:
            # último recurso: gera o que estiver disponível (pode ser parcial)
            if disponiveis:
                logger(f"   Tempo limite atingido. Gerando o que há "
                       f"({disponiveis}).")
                return preparar_para(pasta_saida, data_str, logger)
            logger("   Tempo limite atingido e NADA publicado. Desistindo.")
            return [], ["manha", "tarde", "noite"]


def main():
    data_arg = next((a for a in sys.argv[1:] if not a.startswith("-")), None)
    data_str = data_arg or datetime.now().strftime("%Y-%m-%d")

    print(f"Buscando orações de {data_str} na API ...")
    oracoes = buscar_oracoes(data_str)
    if not oracoes:
        print("Nenhuma oração publicada para essa data (ou ainda é placeholder).")
        sys.exit(1)

    for periodo in ("manha", "tarde", "noite"):
        if periodo in oracoes:
            caminho = gerar_cartao(periodo, oracoes[periodo], data_str)
            print(f"  [{periodo}] gerado: {caminho}")
        else:
            print(f"  [{periodo}] sem texto publicado — pulado.")

    print(f"\nPronto. Veja as imagens em: {PASTA_SAIDA}")
    # abre a pasta no Explorer para conferência
    try:
        os.startfile(PASTA_SAIDA)
    except Exception:
        pass


if __name__ == "__main__":
    main()
