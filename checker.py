from models import Projeto, RegraUrbanistica


def verificar_projeto(projeto_id):
    projeto = Projeto.query.get(projeto_id)

    if not projeto:
        return {
            "status": "Erro",
            "detalhes": ["Projeto não encontrado."]
        }

    regra = RegraUrbanistica.query.filter_by(zona_id=projeto.zona_id).first()

    if not regra:
        return {
            "status": "Sem Regra",
            "detalhes": ["Não existe regra urbanística cadastrada para esta zona."]
        }

    detalhes = []
    conforme = True

    # Altura
    if projeto.altura_proposta <= regra.altura_maxima:
        detalhes.append(f"Altura conforme ({projeto.altura_proposta} <= {regra.altura_maxima})")
    else:
        detalhes.append(f"Altura NÃO conforme ({projeto.altura_proposta} > {regra.altura_maxima})")
        conforme = False

    # Ocupação
    if projeto.ocupacao_proposta <= regra.indice_ocupacao:
        detalhes.append(f"Ocupação conforme ({projeto.ocupacao_proposta}% <= {regra.indice_ocupacao}%)")
    else:
        detalhes.append(f"Ocupação NÃO conforme ({projeto.ocupacao_proposta}% > {regra.indice_ocupacao}%)")
        conforme = False

    # Afastamento
    if projeto.afastamento_proposto >= regra.afastamento_frontal:
        detalhes.append(f"Afastamento conforme ({projeto.afastamento_proposto} >= {regra.afastamento_frontal})")
    else:
        detalhes.append(f"Afastamento NÃO conforme ({projeto.afastamento_proposto} < {regra.afastamento_frontal})")
        conforme = False

    # Uso
    if projeto.uso_proposto.strip().lower() == regra.uso_permitido.strip().lower():
        detalhes.append(f"Uso conforme ({projeto.uso_proposto})")
    else:
        detalhes.append(f"Uso NÃO conforme ({projeto.uso_proposto} ≠ {regra.uso_permitido})")
        conforme = False

    # Densidade
    if projeto.densidade_proposta <= regra.densidade_maxima:
        detalhes.append(f"Densidade conforme ({projeto.densidade_proposta} <= {regra.densidade_maxima})")
    else:
        detalhes.append(f"Densidade NÃO conforme ({projeto.densidade_proposta} > {regra.densidade_maxima})")
        conforme = False

    # Pisos
    if projeto.pisos_propostos <= regra.pisos_maximos:
        detalhes.append(f"Pisos conforme ({projeto.pisos_propostos} <= {regra.pisos_maximos})")
    else:
        detalhes.append(f"Pisos NÃO conforme ({projeto.pisos_propostos} > {regra.pisos_maximos})")
        conforme = False

    status = "Conforme" if conforme else "Não Conforme"

    return {
        "status": status,
        "detalhes": detalhes
    }