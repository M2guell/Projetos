# -*- coding: utf-8 -*-
"""Gera curriculo de Emerson Carlos Baptista focado em Analista de Suporte N1."""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

AZUL = RGBColor(0x1F, 0x3A, 0x5F)
CINZA = RGBColor(0x55, 0x55, 0x55)
PRETO = RGBColor(0x22, 0x22, 0x22)

doc = Document()

# Margens
for s in doc.sections:
    s.top_margin = Inches(0.45)
    s.bottom_margin = Inches(0.4)
    s.left_margin = Inches(0.7)
    s.right_margin = Inches(0.7)

# Estilo base
normal = doc.styles['Normal']
normal.font.name = 'Calibri'
normal.font.size = Pt(9.5)
normal.font.color.rgb = PRETO


def set_space(p, before=0, after=4, line=1.08):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line


def nome(texto):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(texto)
    r.font.size = Pt(19)
    r.font.bold = True
    r.font.color.rgb = AZUL
    set_space(p, 0, 1)


def subtitulo(texto):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(texto)
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = CINZA
    set_space(p, 0, 1)


def contato(texto):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(texto)
    r.font.size = Pt(8.5)
    r.font.color.rgb = CINZA
    set_space(p, 0, 5)


def secao(titulo):
    p = doc.add_paragraph()
    r = p.add_run(titulo.upper())
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = AZUL
    set_space(p, 6, 2)
    # linha inferior
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '2')
    bottom.set(qn('w:color'), '1F3A5F')
    pbdr.append(bottom)
    pPr.append(pbdr)


def corpo(texto, bold_prefix=None, after=3):
    p = doc.add_paragraph()
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.font.bold = True
    r2 = p.add_run(texto)
    set_space(p, 0, after)
    return p


def experiencia(cargo, empresa, periodo, bullets):
    p = doc.add_paragraph()
    r = p.add_run(cargo)
    r.font.bold = True
    r.font.size = Pt(10.5)
    r.font.color.rgb = AZUL
    r4 = p.add_run("   |   " + periodo)
    r4.font.size = Pt(8.5)
    r4.font.color.rgb = CINZA
    r4.font.italic = True
    set_space(p, 4, 0)
    p2 = doc.add_paragraph()
    r2 = p2.add_run(empresa)
    r2.font.bold = True
    r2.font.size = Pt(9.5)
    set_space(p2, 0, 1)
    for b in bullets:
        bp = doc.add_paragraph(style='List Bullet')
        bp.add_run(b)
        bp.paragraph_format.space_after = Pt(1)
        bp.paragraph_format.line_spacing = 1.0
        for run in bp.runs:
            run.font.size = Pt(9.5)


# ===================== CABECALHO =====================
nome("EMERSON CARLOS BAPTISTA")
subtitulo("Analista de Suporte / Service Desk - Nivel 1")
contato("Bebedouro/SP  \u2022  (17) 99651-3812  \u2022  emersoncb@live.com  \u2022  linkedin.com/in/emerson-baptista  \u2022  CNH AC")

# ===================== RESUMO =====================
secao("Resumo Profissional")
p_resumo = corpo(
    "Profissional com experiencia em atendimento ao usuario e apoio na operacao de sistemas, "
    "habituado a registrar, priorizar e acompanhar chamados usando a ferramenta TOPdesk. "
    "Rotina com instalacao e configuracao de software, sistemas Windows e pacote Office, "
    "alem de automacao de processos com Python, VBA e SAP Script. Perfil organizado e "
    "orientado ao atendimento, cursando graduacao em Banco de Dados. Busco atuar como "
    "Analista de Suporte Nivel 1, aplicando foco no usuario e boas praticas de gestao de chamados.",
    after=3,
)
for run in p_resumo.runs:
    run.font.size = Pt(9.5)
p_resumo.paragraph_format.line_spacing = 1.02

# ===================== COMPETENCIAS =====================
secao("Competencias Tecnicas")
comp = [
    ("Suporte & Atendimento: ", "Gestao de chamados (TOPdesk), atendimento ao usuario, suporte de primeiro nivel, apoio na operacao de sistemas."),
    ("Sistemas & Office: ", "Windows, Microsoft Office (Word, Excel avancado), instalacao e configuracao de software."),
    ("ERP & Sistemas: ", "SAP S/4HANA (modulo FI-AP), PAGFOR."),
    ("Automacao & Scripts: ", "Python, VBA, SAP Script."),
    ("Comportamentais: ", "comunicacao, organizacao, trabalho em equipe, resolucao de problemas."),
]
for pref, txt in comp:
    bp = doc.add_paragraph(style='List Bullet')
    r = bp.add_run(pref)
    r.font.bold = True
    r.font.size = Pt(9.5)
    r2 = bp.add_run(txt)
    r2.font.size = Pt(9.5)
    bp.paragraph_format.space_after = Pt(1)
    bp.paragraph_format.line_spacing = 1.0

# ===================== EXPERIENCIA =====================
secao("Experiencia Profissional")

experiencia(
    "Analista Financeiro", "Coopercitrus - Cooperativa de Produtores Rurais", "2019 - atual (6 anos)",
    [
        "Automacao de processos e rotinas com Python, VBA e SAP Script, reduzindo tarefas manuais e erros operacionais.",
        "Operacao do SAP S/4HANA (FI-AP) na secao de Contas a Pagar, banco e carteira.",
        "Apoio a usuarios na operacao dos sistemas, prestando suporte de primeiro nivel e orientacao em rotinas.",
    ],
)
experiencia(
    "Auxiliar Administrativo Financeiro", "Friotec Ar Condicionado e Refrigeracao", "2018 - 2019",
    [
        "Rotinas de pagamento, emissao de notas fiscais e boletos, conciliacao bancaria, cobranca e fechamento mensal.",
    ],
)
experiencia(
    "Assistente Administrativo", "Supermercado Iquegami Ltda", "2012 (3 meses)",
    [
        "Entrada de notas fiscais, conferencia de impostos e custos no departamento de recebimento.",
    ],
)
experiencia(
    "Auxiliar Administrativo", "Romphidraukit Instalacoes Hidraulicas Ltda", "2011 - 2012 (1 ano)",
    [
        "Compras, vendas, faturamento e controle de estoque.",
    ],
)
experiencia(
    "Auxiliar de Escritorio - Financeiro", "Coopercitrus - Cooperativa de Produtores Rurais", "1999 - 2011 (12 anos)",
    [
        "Contas a Pagar e a Receber, banco e carteira, operacao do sistema PAGFOR.",
    ],
)

# ===================== FORMACAO =====================
secao("Formacao Academica")
formacao = [
    ("Graduacao em Banco de Dados", "Faculdade Descomplica - em andamento"),
    ("Tecnico em Contabilidade", "concluido"),
]
for titulo, det in formacao:
    bp = doc.add_paragraph(style='List Bullet')
    r = bp.add_run(titulo + " - ")
    r.font.bold = True
    r.font.size = Pt(9.5)
    r2 = bp.add_run(det)
    r2.font.size = Pt(9.5)
    r2.font.color.rgb = CINZA
    bp.paragraph_format.space_after = Pt(1)
    bp.paragraph_format.line_spacing = 1.0

# ===================== CURSOS =====================
secao("Cursos Complementares")
bp = doc.add_paragraph(style='List Bullet')
bp.add_run("Curso de Informatica - Windows, Word, Excel, Internet e instalacao de software.").font.size = Pt(9.5)
bp.paragraph_format.space_after = Pt(1)
bp.paragraph_format.line_spacing = 1.0

caminho = r"c:\Projetos\Curriculo_Emerson_Baptista_Suporte_N1.docx"
doc.save(caminho)
print("DOCX salvo em:", caminho)
