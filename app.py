import streamlit as st
import pandas as pd
from datetime import datetime
import os
import urllib.parse
from analise import calcular_sistema_completo
from gerar_pdf import gerar_pdf_pro

# --- 1. CONTROLE DE ACESSO (SUA GESTÃO DE VENDAS) ---
# Aqui você cadastra as chaves, o nome da empresa e o status.
# Quando você quiser bloquear alguém, mude "ativo" para "bloqueado".
BANCO_DE_CHAVES = {
    "SOLAR-TESTE-01": {"empresa": "Solar Treinamento", "status": "ativo", "vencimento": "10/12/2025"},
    "SOLAR-ARI-99": {"empresa": "Instaladora Ariquemes", "status": "ativo", "vencimento": "20/01/2026"},
    "SOLAR-PVH-55": {"empresa": "Energia PVH", "status": "bloqueado", "vencimento": "01/11/2024"},
}

def validar_login(chave):
    if chave in BANCO_DE_CHAVES:
        dados = BANCO_DE_CHAVES[chave]
        if dados["status"] == "ativo":
            return True, dados["empresa"], dados["vencimento"]
        else:
            return False, "BLOQUEADO", dados["vencimento"]
    return False, "INVALIDO", None

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="Solar PRO RO", layout="wide", page_icon="☀️")

# --- INTERFACE DE LOGIN NA BARRA LATERAL ---
with st.sidebar:
    st.title("🔑 Área de Acesso")
    chave_digitada = st.text_input("Digite sua Chave de Acesso", type="password")
    
    auth = False
    if chave_digitada:
        sucesso, empresa_ou_erro, vencimento = validar_login(chave_digitada)
        if sucesso:
            st.success(f"✅ {empresa_ou_erro}")
            st.info(f"Assinatura válida até: {vencimento}")
            auth = True
        elif empresa_ou_erro == "BLOQUEADO":
            st.error("❌ ACESSO BLOQUEADO. Entre em contato para renovar.")
            st.stop()
        else:
            st.error("❌ Chave Inválida.")
            st.stop()
    else:
        st.warning("Aguardando Chave de Acesso...")
        st.stop()

    st.markdown("---")
    st.header("🏢 Configuração do PDF")
    nome_empresa_pdf = st.text_input("Nome da Empresa no PDF", empresa_ou_erro)
    logo_pdf = st.file_uploader("Suba sua Logomarca", type=['png', 'jpg', 'jpeg'])

# --- PROGRAMA PRINCIPAL (SÓ EXECUTA SE ESTIVER AUTENTICADO) ---
if auth:
    st.title(f"☀️ Gerador de Propostas - {empresa_ou_erro}")

    with st.form("main_form"):
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("👤 Cliente")
            cliente = st.text_input("Nome do cliente")
            cidade = st.selectbox("Cidade (RO)", ["Ariquemes", "Cacoal", "Guajará-Mirim", "Ji-Paraná", "Porto Velho", "Vilhena"])
            tipo = st.radio("Tipo de Imóvel", ["Residencial", "Rural"])
            tensao = st.selectbox("Tensão da Rede", ["220/127 V (Urbano)", "240/120 V (Rural)"])
            estrutura = st.selectbox("Local de Instalação / Estrutura", 
                                    ["Telha Cerâmica", "Telha Metálica", "Telha Fibrocimento", "Laje / Plano", "Solo (Usinas)"])
        
        with c2:
            st.subheader("⚡ Parâmetros")
            consumo = st.number_input("Consumo Médio (kWh/mês)", min_value=1.0, value=500.0)
            p_painel = st.number_input("Potência do Painel (Watts)", value=610)
            ligacao = st.selectbox("Ligação", ["monofasico", "bifasico", "trifasico"])
            possui_trafo = st.toggle("Possui Trafo Dedicado?")
            trafo_kva = st.number_input("Potência do Trafo (kVA)", value=10) if possui_trafo else 0

        btn = st.form_submit_button("GERAR PROPOSTA COMPLETA")

    if btn:
        if not cliente:
            st.error("Preencha o nome do cliente!")
        else:
            dados = {
                "cliente": cliente, "tipo": tipo.lower(), "cidade": cidade,
                "kwh_mensal": consumo, "painel_w": p_painel, "ligacao": ligacao,
                "tensao_rede": tensao, "trafo_dedicado": possui_trafo, 
                "trafo_kva": trafo_kva, "estrutura": estrutura
            }
            
            res = calcular_sistema_completo(dados)
            pdf_path = gerar_pdf_pro(res, logo_pdf, nome_empresa_pdf)
            
            st.success(f"✅ Proposta Gerada!")
            
            col_down, col_zap = st.columns(2)
            with col_down:
                with open(pdf_path, "rb") as f:
                    st.download_button("📥 BAIXAR PDF", f, file_name=pdf_path)
            
            with col_zap:
                # Formatação de moeda para o Zap
                eco_mes = f"R$ {res['economia']}".replace(".", ",")
                texto_zap = f"Olá {cliente}, sua proposta solar de {res['pot_kwp']}kWp está pronta! Economia mensal de {eco_mes}."
                link_zap = f"https://wa.me/?text={urllib.parse.quote(texto_zap)}"
                st.link_button("📲 ENVIAR WHATSAPP", link_zap)