import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.utils import ImageReader
import os

def gerar_grafico(cidade, geracao_mensal):
    meses = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
    sazonalidade = [0.85, 0.82, 0.88, 0.95, 1.05, 1.15, 1.20, 1.18, 1.02, 0.95, 0.90, 0.85]
    plt.figure(figsize=(7, 2.5))
    plt.bar(meses, [geracao_mensal * s for s in sazonalidade], color='#2563eb')
    plt.title(f"Geração Mensal Estimada (kWh) - {cidade}", fontsize=9)
    plt.tight_layout()
    path = "temp_graf.png"
    plt.savefig(path, transparent=True, dpi=150)
    plt.close()
    return path

def gerar_pdf_pro(res, logo_file, nome_empresa):
    nome_arquivo = f"PROPOSTA_{res['cliente'].replace(' ', '_')}.pdf"
    doc = SimpleDocTemplate(nome_arquivo, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    styles = getSampleStyleSheet()
    e = []

    if logo_file:
        logo_file.seek(0)
        e.append(Image(logo_file, width=70, height=35, kind='proportional'))
    
    e.append(Paragraph(f"<font color='#1e3a8a' size=9><b>{nome_empresa}</b></font>", styles['Normal']))
    e.append(Paragraph("PROPOSTA TÉCNICA COMERCIAL", ParagraphStyle('Tit', parent=styles['Title'], fontSize=18, textColor=colors.HexColor("#1e3a8a"), spaceAfter=10)))
    
    info_rede = f"{res['tensao_rede']} | {res['ligacao'].capitalize()}"
    e.append(Paragraph(f"<b>CLIENTE:</b> {res['cliente'].upper()} | <b>LOCAL:</b> {res['cidade'].upper()} | <b>REDE:</b> {info_rede}", styles['Normal']))
    e.append(Spacer(1, 15))

    # 1. Tabela Técnica (Estrutura adicionada aqui)
    e.append(Paragraph("<font color='#1e3a8a'><b>1. CONFIGURAÇÃO DO SISTEMA</b></font>", styles['Normal']))
    data_eq = [
        ["Potência do Sistema", f"{res['pot_kwp']} kWp", "Inversor Sugerido", f"{res['pot_inversor']} kW"],
        ["Qtd. de Painéis", f"{res['num_paineis']} un.", "Painel Selecionado", f"{res['painel_w']} W"],
        ["Área Estimada", f"{res['area']} m²", "Local / Estrutura", res['estrutura']] # DINÂMICO
    ]
    t1 = Table(data_eq, colWidths=[110, 140, 110, 140])
    t1.setStyle(TableStyle([('GRID', (0,0), (-1,-1), 0.5, colors.lightgrey), ('FONTSIZE', (0,0), (-1,-1), 9)]))
    e.append(t1)
    
    graf_path = gerar_grafico(res['cidade'], res['geracao'])
    e.append(Spacer(1, 10))
    e.append(Image(graf_path, width=420, height=150))

    data_tit = [[Paragraph("<b>2. DIMENSIONAMENTO ENERGISA</b>", styles['Normal']), Paragraph("<b>3. ANÁLISE FINANCEIRA</b>", styles['Normal'])]]
    e.append(Table(data_tit, colWidths=[250, 250]))
    
    data_detalhes = [
        [
            Table([
                ["Categoria NDU", res['categoria']], ["Disjuntor CA", f"{res['disjuntor']} A"],
                ["Cabo de Cobre", f"{res['cabo']} mm²"], ["Corrente Nom.", f"{res['corrente']} A"],
                ["Transformador", res['trafo_info']]
            ], colWidths=[90, 130], style=[('GRID', (0,0), (-1,-1), 0.5, colors.lightgrey), ('SIZE', (0,0), (-1,-1), 9)]),
            Table([
                ["Economia Mensal", f"R$ {res['economia']}"], ["Payback", f"{res['payback']} Anos"],
                ["Economia 25 anos", f"R$ {res['economia_25_anos']:,.2f}"],
                ["Geração Média", f"{res['geracao']} kWh"]
            ], colWidths=[100, 120], style=[('GRID', (0,0), (-1,-1), 0.5, colors.lightgrey), ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f0fdf4")), ('SIZE', (0,0), (-1,-1), 9)])
        ]
    ]
    e.append(Table(data_detalhes, colWidths=[250, 250]))

    if res['alerta_trafo']:
        e.append(Spacer(1, 5))
        e.append(Paragraph(f"<b>{res['alerta_trafo']}</b>", ParagraphStyle('Al', textColor=colors.red, fontSize=8)))

    e.append(Spacer(1, 15))
    e.append(Paragraph("<font color='#16a34a'><b>4. SUSTENTABILIDADE</b></font>", styles['Normal']))
    e.append(Paragraph(f"Este sistema evita {res['co2']}kg de CO2/ano, equivalente ao plantio de {res['arvores']} árvores.", styles['Normal']))

    e.append(Spacer(1, 40))
    data_assinatura = [["__________________________________", "__________________________________"],
                       ["Assinatura do Consultor", "Assinatura do Cliente"]]
    t_ass = Table(data_assinatura, colWidths=[250, 250])
    t_ass.setStyle(TableStyle([('ALIGN', (0,0), (-1,-1), 'CENTER'), ('SIZE', (0,0), (-1,-1), 8)]))
    e.append(t_ass)

    doc.build(e)
    if os.path.exists(graf_path): os.remove(graf_path)
    return nome_arquivo