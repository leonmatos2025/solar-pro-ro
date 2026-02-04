import math

DADOS_SOLARES_RO = {
    "Porto Velho": 4.65, "Ji-Paraná": 4.85, "Ariquemes": 4.75, 
    "Vilhena": 4.90, "Cacoal": 4.82, "Guajará-Mirim": 4.60
}

def selecionar_inversor_comercial(potencia_dc):
    POTENCIAS_COMERCIAIS = [1, 1.5, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50, 60, 75, 100]
    for p in POTENCIAS_COMERCIAIS:
        if p >= potencia_dc:
            return p
    return POTENCIAS_COMERCIAIS[-1]

def consultar_tabela_energisa(potencia_kw, tensao_rede, ligacao):
    if "220" in tensao_rede: 
        if ligacao == "monofasico":
            if potencia_kw <= 3.8: return "M1", 32, 6
            if potencia_kw <= 6.3: return "M2", 50, 10
            return "M3", 70, 16
        elif ligacao == "bifasico":
            if potencia_kw <= 10.1: return "B1", 50, 10
            if potencia_kw <= 12.7: return "B2", 63, 16
            return "B3", 80, 25
        else:
            if potencia_kw <= 15.2: return "T1", 40, 10
            if potencia_kw <= 19.0: return "T2", 50, 10
            if potencia_kw <= 26.6: return "T3", 70, 25
            return "T4", 100, 35
    else:
        if ligacao == "monofasico":
            if potencia_kw <= 5.0: return "M1", 50, 10
            if potencia_kw <= 6.5: return "M2", 60, 16
            return "M3", 90, 25
        else:
            if potencia_kw <= 10.0: return "B1", 40, 10
            if potencia_kw <= 15.0: return "B2", 63, 16
            return "B3", 100, 35

def calcular_sistema_completo(dados):
    hsp = DADOS_SOLARES_RO.get(dados['cidade'], 4.5)
    # Solo geralmente tem melhor ventilação, mas mantemos o padrão de segurança
    perdas = 0.80 if dados['tipo'] == "residencial" else 0.75
    
    potencia_necessaria = dados['kwh_mensal'] / (hsp * 30 * perdas)
    num_paineis = math.ceil((potencia_necessaria * 1000) / dados['painel_w'])
    pot_real_kwp = (num_paineis * dados['painel_w']) / 1000
    pot_inversor = selecionar_inversor_comercial(pot_real_kwp)
    
    tensao_v = 220 if "220" in dados['tensao_rede'] else 240
    if dados['ligacao'] == "monofasico": corrente = (pot_inversor * 1000) / tensao_v
    elif dados['ligacao'] == "bifasico": corrente = (pot_inversor * 1000) / tensao_v
    else: corrente = (pot_inversor * 1000) / (math.sqrt(3) * tensao_v)

    categoria, disjuntor, cabo = consultar_tabela_energisa(pot_real_kwp, dados['tensao_rede'], dados['ligacao'])
    
    trafo_info = f"{dados['trafo_kva']} kVA" if dados.get('trafo_dedicado') else "Rede/Compartilhado"
    alerta_trafo = ""
    if dados.get('trafo_dedicado') and pot_inversor > dados['trafo_kva']:
        alerta_trafo = f"⚠️ ALERTA: Inversor ({pot_inversor}kW) maior que o Trafo ({dados['trafo_kva']}kVA)."

    tarifa = 0.88 if dados['tipo'] == "residencial" else 0.75
    geracao_mes = pot_real_kwp * hsp * 30 * perdas
    economia_mes = geracao_mes * tarifa
    
    economia_acumulada = 0
    t_aux = economia_mes * 12
    for _ in range(25):
        economia_acumulada += t_aux
        t_aux *= 1.05 

    payback = (pot_real_kwp * 3300) / (economia_mes * 12) if economia_mes > 0 else 0

    return {
        **dados,
        "pot_kwp": round(pot_real_kwp, 2),
        "num_paineis": num_paineis,
        "pot_inversor": pot_inversor,
        "corrente": round(corrente, 1),
        "categoria": categoria,
        "disjuntor": disjuntor,
        "cabo": cabo,
        "trafo_info": trafo_info,
        "alerta_trafo": alerta_trafo,
        "geracao": round(geracao_mes, 2),
        "economia": round(economia_mes, 2),
        "economia_25_anos": round(economia_acumulada, 2),
        "payback": round(payback, 1),
        "area": round(num_paineis * 2.6, 1),
        "co2": round(geracao_mes * 12 * 0.092, 1),
        "arvores": math.ceil((geracao_mes * 12 * 0.092) / 15),
        "hsp": hsp
    }