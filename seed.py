from app import app
from models import db, Zona, RegraUrbanistica, Projeto
from checker import verificar_projeto


def seed_data():
    with app.app_context():
        db.drop_all()
        db.create_all()

        zona1 = Zona(
            nome="Zona A - Centro Habitacional",
            area_total=120.0,
            area_disponivel=35.0,
            populacao=12000,
            ocupacao_solo=70.0,
            novas_construcoes=15,
            equipamentos_publicos=3,
            crescimento_populacional=4.0,
            latitude=-16.232,
            longitude=39.908
        )

        zona2 = Zona(
            nome="Zona B - Expansão Urbana",
            area_total=200.0,
            area_disponivel=55.0,
            populacao=8500,
            ocupacao_solo=45.0,
            novas_construcoes=8,
            equipamentos_publicos=2,
            crescimento_populacional=6.0,
            latitude=-16.245,
            longitude=39.920
        )

        zona3 = Zona(
            nome="Zona C - Área Costeira",
            area_total=95.0,
            area_disponivel=18.0,
            populacao=16000,
            ocupacao_solo=82.0,
            novas_construcoes=22,
            equipamentos_publicos=1,
            crescimento_populacional=5.5,
            latitude=-16.220,
            longitude=39.940
        )

        db.session.add_all([zona1, zona2, zona3])
        db.session.commit()

        regra1 = RegraUrbanistica(
            zona_id=zona1.id,
            altura_maxima=12.0,
            indice_ocupacao=60.0,
            afastamento_frontal=5.0,
            uso_permitido="Habitação",
            densidade_maxima=250.0,
            pisos_maximos=3
        )

        regra2 = RegraUrbanistica(
            zona_id=zona2.id,
            altura_maxima=18.0,
            indice_ocupacao=50.0,
            afastamento_frontal=4.0,
            uso_permitido="Habitação",
            densidade_maxima=180.0,
            pisos_maximos=4
        )

        regra3 = RegraUrbanistica(
            zona_id=zona3.id,
            altura_maxima=10.0,
            indice_ocupacao=40.0,
            afastamento_frontal=6.0,
            uso_permitido="Turismo",
            densidade_maxima=120.0,
            pisos_maximos=2
        )

        db.session.add_all([regra1, regra2, regra3])
        db.session.commit()

        projeto1 = Projeto(
            nome="Residencial Sol",
            zona_id=zona1.id,
            altura_proposta=10.0,
            ocupacao_proposta=55.0,
            afastamento_proposto=5.0,
            uso_proposto="Habitação",
            densidade_proposta=200.0,
            pisos_propostos=2,
            resultado="Pendente",
            latitude=-16.231,
            longitude=39.907
        )

        projeto2 = Projeto(
            nome="Edifício Mar Azul",
            zona_id=zona3.id,
            altura_proposta=14.0,
            ocupacao_proposta=60.0,
            afastamento_proposto=3.0,
            uso_proposto="Comércio",
            densidade_proposta=180.0,
            pisos_propostos=4,
            resultado="Pendente",
            latitude=-16.221,
            longitude=39.941
        )

        projeto3 = Projeto(
            nome="Bairro Verde",
            zona_id=zona2.id,
            altura_proposta=16.0,
            ocupacao_proposta=48.0,
            afastamento_proposto=4.0,
            uso_proposto="Habitação",
            densidade_proposta=150.0,
            pisos_propostos=3,
            resultado="Pendente",
            latitude=-16.246,
            longitude=39.919
        )

        db.session.add_all([projeto1, projeto2, projeto3])
        db.session.commit()

        projetos = [projeto1, projeto2, projeto3]
        for projeto in projetos:
            resultado = verificar_projeto(projeto.id)
            projeto.resultado = resultado["status"]

        db.session.commit()
        print("Seed executado com sucesso!")


if __name__ == "__main__":
    seed_data()