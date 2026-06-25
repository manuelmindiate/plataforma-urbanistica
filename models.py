from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Zona(db.Model):
    __tablename__ = "zonas"

    id = db.Column(db.Integer, primary_key=True)

    nome = db.Column(db.String(150), nullable=False, unique=True)
    area_total = db.Column(db.Float, nullable=False)
    area_disponivel = db.Column(db.Float, nullable=False)
    populacao = db.Column(db.Integer, nullable=False)
    ocupacao_solo = db.Column(db.Float, nullable=False)
    novas_construcoes = db.Column(db.Integer, nullable=False, default=0)
    equipamentos_publicos = db.Column(db.Integer, nullable=False, default=0)
    crescimento_populacional = db.Column(db.Float, nullable=False, default=0)

    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)

    regras = db.relationship(
        "RegraUrbanistica",
        backref="zona",
        lazy=True,
        cascade="all, delete-orphan"
    )

    projetos = db.relationship(
        "Projeto",
        backref="zona",
        lazy=True,
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Zona {self.nome}>"


class RegraUrbanistica(db.Model):
    __tablename__ = "regras_urbanisticas"

    id = db.Column(db.Integer, primary_key=True)
    zona_id = db.Column(db.Integer, db.ForeignKey("zonas.id"), nullable=False)

    altura_maxima = db.Column(db.Float, nullable=False)
    indice_ocupacao = db.Column(db.Float, nullable=False)
    afastamento_frontal = db.Column(db.Float, nullable=False)
    uso_permitido = db.Column(db.String(100), nullable=False)
    densidade_maxima = db.Column(db.Float, nullable=False)
    pisos_maximos = db.Column(db.Integer, nullable=False)

    def __repr__(self):
        return f"<RegraUrbanistica Zona {self.zona_id}>"


class Projeto(db.Model):
    __tablename__ = "projetos"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), nullable=False)

    zona_id = db.Column(db.Integer, db.ForeignKey("zonas.id"), nullable=False)

    altura_proposta = db.Column(db.Float, nullable=False)
    ocupacao_proposta = db.Column(db.Float, nullable=False)
    afastamento_proposto = db.Column(db.Float, nullable=False)
    uso_proposto = db.Column(db.String(100), nullable=False)
    densidade_proposta = db.Column(db.Float, nullable=False)
    pisos_propostos = db.Column(db.Integer, nullable=False)

    resultado = db.Column(db.String(50), default="Pendente")

    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)

    def __repr__(self):
        return f"<Projeto {self.nome}>"