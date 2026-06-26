def classificar_zona(zona):
    score = 0

    if zona.crescimento_populacional >= 6:
        score += 3
    elif zona.crescimento_populacional >= 3:
        score += 2
    else:
        score += 1

    if zona.ocupacao_solo >= 80:
        score += 3
    elif zona.ocupacao_solo >= 50:
        score += 2
    else:
        score += 1

    if zona.novas_construcoes >= 20:
        score += 3
    elif zona.novas_construcoes >= 10:
        score += 2
    else:
        score += 1

    if zona.equipamentos_publicos <= 1:
        score += 3
    elif zona.equipamentos_publicos <= 3:
        score += 2
    else:
        score += 1

    if zona.area_disponivel <= 20:
        score += 3
    elif zona.area_disponivel <= 40:
        score += 2
    else:
        score += 1

    if score >= 13:
        nivel = "Alta"
    elif score >= 9:
        nivel = "Média"
    else:
        nivel = "Baixa"

    return nivel, score


def calcular_indicadores_zona(zona):
    nivel, score = classificar_zona(zona)

    return {
        "nome": zona.nome,
        "crescimento_populacional": zona.crescimento_populacional,
        "ocupacao_solo": zona.ocupacao_solo,
        "novas_construcoes": zona.novas_construcoes,
        "equipamentos_publicos": zona.equipamentos_publicos,
        "area_disponivel": zona.area_disponivel,
        "populacao": zona.populacao,
        "nivel_pressao": nivel,
        "score_pressao": score
    }


def gerar_alertas(zonas):
    alertas = []

    for zona in zonas:
        nivel, score = classificar_zona(zona)

        if nivel == "Alta":
            alertas.append(f"Atenção: a zona '{zona.nome}' apresenta pressão urbana ALTA (score {score}).")
        elif nivel == "Média":
            alertas.append(f"A zona '{zona.nome}' apresenta pressão urbana MÉDIA (score {score}).")

    return alertas