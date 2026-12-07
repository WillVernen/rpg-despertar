import random

from core import combate, ui
from core.dados import itens
from core.entidades import Inimigo, Jogador

LUZ = {
    "id": "luz_farol",
    "a_cada": 3,
    "aviso": "O feixe se aproxima...",
    "texto": "A luz do Farol varre a ponte!",
    "efeito": "expor",
}
FALA = {"id": "fala_ponte", "vida_abaixo": 0.5, "texto": "Você desenhou esta ponte."}
EM_GUARDA = {
    "flag": "sombras_alertadas",
    "nome": "Em Guarda",
    "bonus": {"ataque": 4},
    "texto": "Ele estava esperando por você.",
}
ROUBO = {
    "id": "roubar",
    "peso": 1,
    "multiplicador": 0,
    "intencao": "Os dedos dele se esticam para a sua mão...",
    "golpe": "agarra a sua mão",
    "roubar": ["anel_emblema_apagado"],
}


class RngFixo:
    def uniform(self, a, b):
        return 1.0

    def random(self):
        return 0.99


def sentinela(**extras):
    dados = {"eventos": [LUZ, FALA], "modificadores": [EM_GUARDA]}
    dados.update(extras)
    return Inimigo("Sentinela", 4, 100, 10, 10, **dados)


def colecionador(**extras):
    return Inimigo("Colecionador", 3, 100, 8, 0, acoes=[ROUBO], foge_com=0.5, **extras)


def _lutar(heroi, inimigo, entradas, monkeypatch):
    monkeypatch.setattr(combate.time, "sleep", lambda _s: None)
    saida = []
    fila = iter(entradas)
    ui.configurar_io(entrada=lambda _p="": next(fila), saida=saida.append)
    try:
        resultado = combate.iniciar_combate(heroi, inimigo)
    finally:
        ui.configurar_io()
    return resultado, "\n".join(saida)


# --- eventos por turno ---


def test_evento_periodico_dispara_a_cada_n_turnos_e_expoe():
    inimigo = sentinela()
    disparos = [t for t in range(1, 10) if LUZ in combate.iniciar_turno(inimigo, t)]
    assert disparos == [3, 6, 9]
    assert inimigo.exposto and inimigo.calcular_defesa() == 0
    combate.encerrar_rodada(Jogador("H"), inimigo)
    assert not inimigo.exposto and inimigo.calcular_defesa() == 10


def test_aviso_aparece_no_turno_anterior():
    inimigo = sentinela()
    assert [t for t in range(1, 7) if combate.avisos_do_turno(inimigo, t)] == [2, 5]


def test_fala_por_vida_dispara_uma_vez_e_sem_aviso():
    inimigo = sentinela()
    assert FALA not in combate.iniciar_turno(inimigo, 1)
    inimigo.receber_dano(50, ignorar_defesa=True)
    assert combate.avisos_do_turno(inimigo, 1) == []
    assert FALA in combate.iniciar_turno(inimigo, 2)
    assert FALA not in combate.iniciar_turno(inimigo, 4)


def test_evento_de_turno_fixo_dispara_uma_vez():
    evento = {"id": "grito", "turno": 2, "aviso": "Ele respira fundo...", "texto": "Grito!"}
    inimigo = Inimigo("X", 1, 50, 5, 0, eventos=[evento])
    assert combate.avisos_do_turno(inimigo, 1) == ["Ele respira fundo..."]
    assert [t for t in range(1, 6) if combate.iniciar_turno(inimigo, t)] == [2]


def test_luz_do_farol_no_combate_avisa_e_narra(monkeypatch):
    heroi = Jogador("H")
    heroi.vida = heroi.vida_maxima = 10_000
    inimigo = sentinela()
    inimigo.vida_maxima = inimigo.vida = 10_000
    resultado, texto = _lutar(heroi, inimigo, ["3", "3", "3", "5"] * 20, monkeypatch)
    assert "O feixe se aproxima..." in texto
    assert "A luz do Farol varre a ponte!" in texto
    assert resultado == "fuga"


# --- modificadores vindos de flags ---


def test_modificador_so_vale_com_a_flag():
    inimigo = sentinela()
    assert combate.aplicar_modificadores(inimigo, {}) == []
    assert inimigo.calcular_ataque() == 10
    assert combate.aplicar_modificadores(inimigo, {"sombras_alertadas": True}) == [EM_GUARDA]
    assert inimigo.calcular_ataque() == 14
    assert inimigo.ativos == ["Em Guarda"]
    combate.aplicar_modificadores(inimigo, {"sombras_alertadas": True})
    assert inimigo.calcular_ataque() == 14  # reaplicar não acumula


def test_combate_anuncia_o_modificador(monkeypatch):
    heroi = Jogador("H")
    heroi.progresso["sombras_alertadas"] = True
    inimigo = sentinela()
    inimigo.vida = 1
    resultado, texto = _lutar(heroi, inimigo, ["1"], monkeypatch)
    assert resultado == "vitoria"
    assert "[Em Guarda] Ele estava esperando por você." in texto


# --- itens de dano ---


def test_oleo_solar_so_em_combate_e_ignora_defesa():
    heroi = Jogador("H")
    heroi.adicionar_item("oleo_solar", 2)
    assert not heroi.pode_usar_item("oleo_solar")
    assert heroi.pode_usar_item("oleo_solar", em_combate=True)
    alvo = Inimigo("Sombra", 4, 500, 5, 50, afinidades={"fogo": 2.0})
    dano, _ = combate.usar_item_de_dano(heroi, alvo, "oleo_solar", RngFixo())
    assert dano == itens.ITENS["oleo_solar"]["valor"] * 2
    assert heroi.inventario["oleo_solar"] == 1


def test_item_de_dano_pelo_menu_de_combate(monkeypatch):
    heroi = Jogador("H")
    heroi.adicionar_item("oleo_solar")
    inimigo = Inimigo("Alvo", 1, 30, 1, 0)
    resultado, texto = _lutar(heroi, inimigo, ["4", "1"], monkeypatch)
    assert resultado == "vitoria"
    assert "Frasco de Óleo Solar" in texto
    assert not heroi.tem_item("oleo_solar")


# --- fuga do inimigo ---


def test_inimigo_foge_com_a_fracao_de_vida():
    inimigo = colecionador()
    assert not combate.inimigo_foge(inimigo)
    inimigo.receber_dano(50, ignorar_defesa=True)
    assert combate.inimigo_foge(inimigo)
    assert not combate.inimigo_foge(Inimigo("X", 1, 10, 1, 0))


def test_combate_termina_quando_o_inimigo_foge(monkeypatch):
    heroi = Jogador("H")
    heroi.equipar("espada_curta_ferro")
    inimigo = colecionador(msg_fuga="Ele some entre os frascos.")
    inimigo.vida = 55
    resultado, texto = _lutar(heroi, inimigo, ["1"] * 10, monkeypatch)
    assert resultado == "inimigo_fugiu"
    assert "Ele some entre os frascos." in texto


# --- Roubar ---


def test_roubar_leva_o_anel_equipado_sem_dano():
    heroi = Jogador("H")
    heroi.equipar("anel_emblema_apagado")
    inimigo = colecionador()
    resultado = combate.resolver_turno_inimigo(inimigo, heroi, ROUBO, rng=RngFixo())
    assert resultado["roubado"] == "anel_emblema_apagado"
    assert resultado["dano"] == 0 and heroi.vida == heroi.vida_maxima
    assert not heroi.possui("anel_emblema_apagado")
    assert inimigo.itens_roubados == ["anel_emblema_apagado"]


def test_defender_impede_o_roubo():
    heroi = Jogador("H")
    heroi.adicionar_item("anel_emblema_apagado")
    inimigo = colecionador()
    resultado = combate.resolver_turno_inimigo(inimigo, heroi, ROUBO, defendendo=True)
    assert resultado["roubo_bloqueado"] and resultado["roubado"] is None
    assert heroi.possui("anel_emblema_apagado")


def test_roubar_sem_o_item_nao_leva_nada():
    resultado = combate.resolver_turno_inimigo(colecionador(), Jogador("H"), ROUBO)
    assert resultado["roubado"] is None and not resultado["roubo_bloqueado"]


def test_roubo_no_combate_mostra_aviso_e_narra(monkeypatch):
    heroi = Jogador("H")
    heroi.equipar("anel_emblema_apagado")
    inimigo = colecionador()
    inimigo.vida = 51
    resultado, texto = _lutar(heroi, inimigo, ["6", "", "1"] * 5, monkeypatch)
    assert "Os dedos dele se esticam para a sua mão..." in texto
    assert resultado == "inimigo_fugiu"


# --- simulador ---


def test_simulador_usa_eventos_flags_itens_e_fuga():
    from tools import simular

    heroi = simular.criar_heroi(
        level=3, extras={"oleo_solar": 1}, flags=["sombras_alertadas"]
    )
    assert heroi.progresso["sombras_alertadas"] and heroi.tem_item("oleo_solar")
    assert simular.escolher_acao(heroi, "atacar") == "item_dano"
    assert simular.perigosa(ROUBO)

    inimigo = colecionador()
    venceu, _ = simular.simular_combate(heroi, inimigo, rng=random.Random(0))
    assert venceu and combate.inimigo_foge(inimigo)
    assert not heroi.tem_item("oleo_solar")


def test_simulador_usa_habilidade_que_rende_mais_e_pocao_de_mana():
    from core.dados.inimigos import criar_inimigo
    from tools import simular

    heroi = simular.criar_heroi(
        level=3,
        arma="espada_curta_ferro",
        acessorio="amuleto_vigia",
        habilidades=["chama_sombria"],
        extras={"pocao_mana": 1},
    )
    assert heroi.equipado("acessorio") == "amuleto_vigia"
    assert heroi.mana == heroi.mana_maxima == 80
    espectro = criar_inimigo("espectro_nevoa")  # defesa alta, fraco a fogo
    assert simular.escolher_acao(heroi, "atacar", inimigo=espectro) == "chama_sombria"
    heroi.mana = 0
    assert simular.escolher_acao(heroi, "atacar", inimigo=espectro) == "pocao_mana"
    lobo = criar_inimigo("lobo_corrompido")  # defesa baixa: o ataque comum rende mais
    heroi.mana = heroi.mana_maxima
    heroi.habilidades = ["golpe_pesado"]
    assert simular.escolher_acao(heroi, "atacar", inimigo=lobo) == "golpe_pesado"
    heroi.habilidades = []
    assert simular.escolher_acao(heroi, "atacar", inimigo=lobo) == "atacar"


def test_cenarios_do_capitulo_1_rodam_os_9_casos():
    from tools import cenarios_cap1

    rng = random.Random(0)
    for anel, dados in cenarios_cap1.ANEL.items():
        assert cenarios_cap1.custo_compras(dados["compras"]) <= dados["dinheiro"], anel
        for destino, bastiao in cenarios_cap1.BASTIAO.items():
            _, resultado, *_ = cenarios_cap1.campanha(anel, destino, "chama", "reativa", rng)
            assert set(resultado) <= set(bastiao["lutas"]) | {"heitor"}
