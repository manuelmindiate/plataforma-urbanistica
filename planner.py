def calcular_indicadores_zona(zona):
    if zona.area_total and zona.area_total > 0:
        densidade_pop = zona.populacao / zona.area_total
    else:
        densidade_pop = 0

    score = 0

    if zona.crescimento_populacional >= 5:
        score += 3
    elif zona.crescimento_populacional >= 3:
        score += 2
    else:
        score += 1

    if zona.ocupacao_solo >= 80:
        score += 3
    elif zona.ocupacao_solo >= 60:
        score += 2
    else:
        score += 1

    if zona.novas_construcoes >= 20:
        score += 3
    elif zona.novas_construcoes >= 10:
        score += 2
    else:
        score += 1

    if zona.area_disponivel <= 20:
        score += 3
    elif zona.area_disponivel <= 40:
        score += 2
    else:
        score += 1

    if zona.equipamentos_publicos <= 1:
        score += 3
    elif zona.equipamentos_publicos <= 3:
        score += 2
    else:
        score += 1

    if score >= 13:
        nivel_pressao = "Alta"
        risco = "Crítico"
        recomendacao = "Priorizar intervenção urbana, reforçar infraestruturas e limitar novas ocupações."
    elif score >= 9:
        nivel_pressao = "Média"
        risco = "Atenção"
        recomendacao = "Monitorizar crescimento, reforçar equipamentos públicos e avaliar expansão controlada."
    else:
        nivel_pressao = "Baixa"
        risco = "Estável"
        recomendacao = "Zona com margem de crescimento, adequada para planeamento urbano controlado."

    return {
        "densidade_populacional": round(densidade_pop, 2),
        "score_pressao": score,
        "nivel_pressao": nivel_pressao,
        "risco": risco,
        "recomendacao": recomendacao
    }


def classificar_zona(zona):
    indicadores = calcular_indicadores_zona(zona)
    return indicadores["nivel_pressao"], indicadores["score_pressao"]


def gerar_alertas(zona):
    indicadores = calcular_indicadores_zona(zona)
    alertas = []

    if indicadores["nivel_pressao"] == "Alta":
        alertas.append("Zona com pressão urbana alta: risco de saturação do solo e sobrecarga de infraestruturas.")
    elif indicadores["nivel_pressao"] == "Média":
        alertas.append("Zona em atenção: crescimento urbano exige monitorização e controlo.")
    else:
        alertas.append("Zona com pressão urbana baixa: situação relativamente estável.")

    if zona.area_disponivel <= 20:
        alertas.append("Área disponível muito baixa: a zona aproxima-se do limite de expansão.")
    elif zona.area_disponivel <= 40:
        alertas.append("Área disponível moderada: recomenda-se planeamento de ocupação controlada.")
    else:
        alertas.append("Área disponível favorável para expansão urbana planeada.")

    if zona.equipamentos_publicos <= 1:
        alertas.append("Défice de equipamentos públicos: prioridade para escolas, postos de saúde ou infraestruturas comunitárias.")
    elif zona.equipamentos_publicos <= 3:
        alertas.append("Equipamentos públicos limitados: avaliar necessidade de reforço.")
    else:
        alertas.append("Nível de equipamentos públicos aceitável.")

    if zona.ocupacao_solo >= 80:
        alertas.append("Ocupação do solo muito elevada: risco de adensamento excessivo.")
    elif zona.ocupacao_solo >= 60:
        alertas.append("Ocupação do solo moderada/alta: acompanhar evolução urbanística.")
    else:
        alertas.append("Ocupação do solo dentro de níveis mais confortáveis.")

    return alertas