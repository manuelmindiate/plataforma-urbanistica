import os
from flask import Flask, render_template, request, redirect, url_for, flash
from models import db, Zona, RegraUrbanistica, Projeto
from checker import verificar_projeto
from planner import classificar_zona, gerar_alertas

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///urbanrule.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "urbanrule_secret"

db.init_app(app)

# =========================================================
# DASHBOARD
# =========================================================
@app.route("/")
def index():
    zonas = Zona.query.all()
    projetos = Projeto.query.all()

    total_zonas = len(zonas)
    total_projetos = len(projetos)
    conformes = len([p for p in projetos if p.resultado == "Conforme"])
    nao_conformes = len([p for p in projetos if p.resultado == "Não Conforme"])
    pendentes = len([p for p in projetos if p.resultado == "Pendente"])

    zonas_analise = []
    for zona in zonas:
        indicadores = calcular_indicadores_zona(zona)

        zonas_analise.append({
            "id": zona.id,
            "nome": zona.nome,
            "crescimento_populacional": zona.crescimento_populacional,
            "ocupacao_solo": zona.ocupacao_solo,
            "novas_construcoes": zona.novas_construcoes,
            "equipamentos_publicos": zona.equipamentos_publicos,
            "area_disponivel": zona.area_disponivel,
            "densidade_populacional": indicadores["densidade_populacional"],
            "nivel": indicadores["nivel_pressao"],
            "score": indicadores["score_pressao"],
            "risco": indicadores["risco"],
            "recomendacao": indicadores["recomendacao"]
        })

    projetos_recentes = Projeto.query.order_by(Projeto.id.desc()).limit(5).all()

    labels_zonas = [z.nome for z in zonas]
    crescimento_data = [z.crescimento_populacional for z in zonas]
    ocupacao_data = [z.ocupacao_solo for z in zonas]
    pressao_scores = [calcular_indicadores_zona(z)["score_pressao"] for z in zonas]

    zona_mais_critica = None
    if zonas_analise:
        zona_mais_critica = max(zonas_analise, key=lambda z: z["score"])

    return render_template(
        "index.html",
        total_zonas=total_zonas,
        total_projetos=total_projetos,
        conformes=conformes,
        nao_conformes=nao_conformes,
        pendentes=pendentes,
        zonas_analise=zonas_analise,
        projetos_recentes=projetos_recentes,
        labels_zonas=labels_zonas,
        crescimento_data=crescimento_data,
        ocupacao_data=ocupacao_data,
        pressao_scores=pressao_scores,
        zona_mais_critica=zona_mais_critica
    )


# =========================================================
# ZONAS
# =========================================================
@app.route("/zonas")
def listar_zonas():
    zonas = Zona.query.all()
    return render_template("zonas.html", zonas=zonas, classificar_zona=classificar_zona)


@app.route("/zonas/nova", methods=["GET", "POST"])
def nova_zona():
    if request.method == "POST":
        try:
            zona = Zona(
                nome=request.form["nome"],
                area_total=float(request.form["area_total"]),
                area_disponivel=float(request.form["area_disponivel"]),
                populacao=int(request.form["populacao"]),
                ocupacao_solo=float(request.form["ocupacao_solo"]),
                novas_construcoes=int(request.form["novas_construcoes"]),
                equipamentos_publicos=int(request.form["equipamentos_publicos"]),
                crescimento_populacional=float(request.form["crescimento_populacional"]),
                latitude=float(request.form["latitude"]) if request.form["latitude"] else None,
                longitude=float(request.form["longitude"]) if request.form["longitude"] else None
            )
            db.session.add(zona)
            db.session.commit()
            flash("Zona cadastrada com sucesso!", "success")
            return redirect(url_for("listar_zonas"))
        except Exception as e:
            db.session.rollback()
            flash(f"Erro ao cadastrar zona: {str(e)}", "danger")

    return render_template("nova_zona.html")


# =========================================================
# REGRAS
# =========================================================
@app.route("/regras")
def listar_regras():
    regras = RegraUrbanistica.query.all()
    return render_template("regras.html", regras=regras)


@app.route("/regras/nova", methods=["GET", "POST"])
def nova_regra():
    zonas = Zona.query.all()

    if not zonas:
        flash("Primeiro cadastre pelo menos uma zona antes de criar regras.", "danger")
        return redirect(url_for("nova_zona"))

    if request.method == "POST":
        try:
            regra = RegraUrbanistica(
                zona_id=int(request.form["zona_id"]),
                altura_maxima=float(request.form["altura_maxima"]),
                indice_ocupacao=float(request.form["indice_ocupacao"]),
                afastamento_frontal=float(request.form["afastamento_frontal"]),
                uso_permitido=request.form["uso_permitido"],
                densidade_maxima=float(request.form["densidade_maxima"]),
                pisos_maximos=int(request.form["pisos_maximos"]),
            )
            db.session.add(regra)
            db.session.commit()
            flash("Regra urbanística cadastrada com sucesso!", "success")
            return redirect(url_for("listar_regras"))
        except Exception as e:
            db.session.rollback()
            flash(f"Erro ao cadastrar regra: {str(e)}", "danger")

    return render_template("nova_regra.html", zonas=zonas)

    # =========================================================
# PROJETOS
# =========================================================
@app.route("/projetos")
def listar_projetos():
    projetos = Projeto.query.all()
    return render_template("projetos.html", projetos=projetos)


@app.route("/projetos/novo", methods=["GET", "POST"])
def novo_projeto():
    zonas = Zona.query.all()

    if not zonas:
        flash("Primeiro cadastre uma zona antes de submeter um projeto.", "danger")
        return redirect(url_for("nova_zona"))

    if request.method == "POST":
        try:
            projeto = Projeto(
                nome=request.form["nome"],
                zona_id=int(request.form["zona_id"]),
                altura_proposta=float(request.form["altura_proposta"]),
                ocupacao_proposta=float(request.form["ocupacao_proposta"]),
                afastamento_proposto=float(request.form["afastamento_proposto"]),
                uso_proposto=request.form["uso_proposto"],
                densidade_proposta=float(request.form["densidade_proposta"]),
                pisos_propostos=int(request.form["pisos_propostos"]),
                resultado="Pendente",
                latitude=float(request.form["latitude"]) if request.form["latitude"] else None,
                longitude=float(request.form["longitude"]) if request.form["longitude"] else None
            )

            db.session.add(projeto)
            db.session.commit()

            resultado = verificar_projeto(projeto.id)
            projeto.resultado = resultado["status"]
            db.session.commit()

            flash("Projeto submetido e analisado com sucesso!", "success")
            return redirect(url_for("resultado_projeto", projeto_id=projeto.id))

        except Exception as e:
            db.session.rollback()
            flash(f"Erro ao submeter projeto: {str(e)}", "danger")

    return render_template("novo_projeto.html", zonas=zonas)


# =========================================================
# RESULTADO DO PROJETO
# =========================================================
@app.route("/projetos/<int:projeto_id>/resultado")
def resultado_projeto(projeto_id):
    projeto = Projeto.query.get_or_404(projeto_id)
    regra = RegraUrbanistica.query.filter_by(zona_id=projeto.zona_id).first()

    if not regra:
        flash("Não existe regra urbanística cadastrada para a zona deste projeto.", "danger")
        return redirect(url_for("listar_projetos"))

    resultado = verificar_projeto(projeto.id)

    return render_template(
        "resultado.html",
        projeto=projeto,
        regra=regra,
        resultado=resultado
    )


# =========================================================
# MAPA
# =========================================================
@app.route("/mapa")
def mapa_urbano():
    zonas = Zona.query.all()
    projetos = Projeto.query.all()

    zonas_mapa = []
    for zona in zonas:
        nivel, score = classificar_zona(zona)

        if zona.latitude is not None and zona.longitude is not None:
            lat = zona.latitude
            lng = zona.longitude

            poligono = [
                [lat + 0.005, lng - 0.005],
                [lat + 0.005, lng + 0.005],
                [lat - 0.005, lng + 0.005],
                [lat - 0.005, lng - 0.005]
            ]

            zonas_mapa.append({
                "id": zona.id,
                "nome": zona.nome,
                "latitude": zona.latitude,
                "longitude": zona.longitude,
                "crescimento_populacional": zona.crescimento_populacional,
                "ocupacao_solo": zona.ocupacao_solo,
                "novas_construcoes": zona.novas_construcoes,
                "equipamentos_publicos": zona.equipamentos_publicos,
                "area_disponivel": zona.area_disponivel,
                "nivel": nivel,
                "score": score,
                "poligono": poligono
            })

    projetos_mapa = []
    for projeto in projetos:
        if projeto.latitude is not None and projeto.longitude is not None:
            projetos_mapa.append({
                "nome": projeto.nome,
                "latitude": projeto.latitude,
                "longitude": projeto.longitude,
                "resultado": projeto.resultado,
                "zona": projeto.zona.nome if projeto.zona else "Sem zona",
                "altura": projeto.altura_proposta,
                "uso": projeto.uso_proposto,
                "densidade": projeto.densidade_proposta
            })

    return render_template(
        "mapa.html",
        zonas_mapa=zonas_mapa,
        projetos_mapa=projetos_mapa
    )


# =========================================================
# ANÁLISE DETALHADA DA ZONA
# =========================================================
@app.route("/zonas/<int:zona_id>/analise")
def analise_zona(zona_id):
    zona = Zona.query.get_or_404(zona_id)
    indicadores = calcular_indicadores_zona(zona)
    alertas = gerar_alertas(zona)

    return render_template(
        "analise_zona.html",
        zona=zona,
        indicadores=indicadores,
        alertas=alertas
    )


# =========================================================
# RELATÓRIO PDF
# =========================================================
@app.route("/relatorio")
def gerar_relatorio():
    zonas = Zona.query.all()
    projetos = Projeto.query.all()

    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    largura, altura = A4

    y = altura - 50
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, y, "RELATÓRIO URBANRULE+")
    y -= 30

    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, y, f"Total de zonas: {len(zonas)}")
    y -= 20
    pdf.drawString(50, y, f"Total de projetos: {len(projetos)}")
    y -= 30

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Indicadores Urbanos por Zona")
    y -= 25

    pdf.setFont("Helvetica", 10)

    for zona in zonas:
        indicadores = calcular_indicadores_zona(zona)
        alertas = gerar_alertas(zona)

        linhas = [
            f"Zona: {zona.nome}",
            f"Densidade populacional: {indicadores['densidade_populacional']}",
            f"Pressão urbana: {indicadores['nivel_pressao']} (score {indicadores['score_pressao']})",
            f"Risco: {indicadores['risco']}",
            f"Recomendação: {indicadores['recomendacao']}"
        ]

        for alerta in alertas:
            linhas.append(f"- {alerta}")

        for linha in linhas:
            pdf.drawString(50, y, linha)
            y -= 15
            if y < 60:
                pdf.showPage()
                pdf.setFont("Helvetica", 10)
                y = altura - 50

        y -= 10

    pdf.save()
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="relatorio_urbanrule.pdf",
        mimetype="application/pdf"
    )

@app.route("/seed")
def executar_seed():
    from seed import seed_data
    seed_data()
    return "Base populada com sucesso!"


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(host="0.0.0.0", port=5000, debug=True)