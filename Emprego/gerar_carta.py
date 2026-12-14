# -*- coding: utf-8 -*-
"""Carta de apresentacao de Emerson Carlos Baptista - Analista de Suporte N1."""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

AZUL = RGBColor(0x1F, 0x3A, 0x5F)
CINZA = RGBColor(0x55, 0x55, 0x55)
PRETO = RGBColor(0x22, 0x22, 0x22)

doc = Document()
for s in doc.sections:
    s.top_margin = Inches(0.9)
    s.bottom_margin = Inches(0.9)
    s.left_margin = Inches(1.0)
    s.right_margin = Inches(1.0)

normal = doc.styles['Normal']
normal.font.name = 'Calibri'
normal.font.size = Pt(11)
normal.font.color.rgb = PRETO


def espaco(p, before=0, after=10, line=1.15):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line


# Cabecalho
p = doc.add_paragraph()
r = p.add_run("EMERSON CARLOS BAPTISTA")
r.font.size = Pt(18)
r.font.bold = True
r.font.color.rgb = AZUL
espaco(p, 0, 1)

p = doc.add_paragraph()
r = p.add_run("Analista de Suporte / Service Desk - Nivel 1")
r.font.size = Pt(11)
r.font.color.rgb = CINZA
espaco(p, 0, 1)

p = doc.add_paragraph()
r = p.add_run("Bebedouro/SP  |  (17) 99651-3812  |  emersoncb@live.com  |  linkedin.com/in/emerson-baptista")
r.font.size = Pt(9)
r.font.color.rgb = CINZA
espaco(p, 0, 16)

# Corpo
paragrafos = [
    "Prezado(a) Recrutador(a),",

    "Tenho grande interesse na vaga de Analista de Suporte - Nivel 1 e acredito que meu "
    "perfil atende ao que a posicao exige. Ao longo da minha carreira, atuei em funcoes "
    "que combinam atendimento ao usuario, resolucao de problemas e uso de sistemas, "
    "experiencia que me preparou para a rotina de uma mesa de servicos.",

    "Atuei com suporte Help Desk prestando atendimento a clientes e resolvendo demandas "
    "operacionais, e tenho familiaridade com a gestao de chamados pela ferramenta TOPdesk, "
    "incluindo registro, priorizacao e acompanhamento ate a solucao. No dia a dia trabalho "
    "com instalacao e configuracao de software, ambiente Windows e pacote Office, alem de "
    "automatizar processos com Python, VBA e SAP Script, reduzindo tarefas manuais e erros.",

    "Estou cursando graduacao em Banco de Dados pela Faculdade Descomplica, o que reforca "
    "meu interesse em consolidar a carreira na area de tecnologia e suporte. Sou uma pessoa "
    "organizada, comunicativa e focada na satisfacao do usuario.",

    "Coloco-me a disposicao para uma entrevista e agradeco a oportunidade de apresentar "
    "minhas qualificacoes. Em anexo, envio meu curriculo com mais detalhes.",

    "Atenciosamente,",
    "Emerson Carlos Baptista",
]

for i, txt in enumerate(paragrafos):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if 0 < i < len(paragrafos) - 2 else WD_ALIGN_PARAGRAPH.LEFT
    p.add_run(txt)
    espaco(p, 0, 10)

caminho = r"c:\Projetos\Carta_Apresentacao_Emerson_Baptista.docx"
doc.save(caminho)
print("Carta salva em:", caminho)
