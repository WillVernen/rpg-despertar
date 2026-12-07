import pytest

from core import narrativa, ui
from core.dados.fragmentos import FRAGMENTOS, FRAGMENTOS_PARA_FINAL_3
from core.entidades import Jogador


@pytest.fixture
def heroi():
    return Jogador("Teste")


@pytest.fixture
def terminal_falso():
    respostas = []
    saida = []

    def entrada(prompt=""):
        saida.append(prompt)
        return respostas.pop(0) if respostas else ""

    ui.configurar_io(entrada=entrada, saida=saida.append)
    yield respostas, saida
    ui.configurar_io()


# --- catálogo ---


def test_catalogo_tem_9_fragmentos_numerados():
    assert sorted(f["numero"] for f in FRAGMENTOS.values()) == list(range(1, 10))


def test_flashbacks_curtos_e_sem_marcador_quebrado():
    heroi = Jogador("X", genero="feminino")
    for fragmento_id, dados in FRAGMENTOS.items():
        assert 1 <= len(dados["flashback"]) <= 6, fragmento_id
        for linha in narrativa.texto_flashback(heroi, fragmento_id):
            assert "{" not in linha and "}" not in linha


# --- fragmentos ---


def test_registrar_conta_uma_vez(heroi):
    assert narrativa.registrar_fragmento(heroi, "anel_estatua")
    assert not narrativa.registrar_fragmento(heroi, "anel_estatua")
    assert narrativa.total_fragmentos(heroi) == 1
    assert narrativa.tem_fragmento(heroi, "anel_estatua")


def test_fragmento_desconhecido_falha(heroi):
    with pytest.raises(KeyError):
        narrativa.registrar_fragmento(heroi, "nao_existe")


def test_perder_fragmento(heroi):
    narrativa.registrar_fragmento(heroi, "anel_estatua")
    assert narrativa.perder_fragmento(heroi, "anel_estatua")
    assert not narrativa.perder_fragmento(heroi, "anel_estatua")
    assert narrativa.total_fragmentos(heroi) == 0


def test_final_3_exige_minimo(heroi):
    ids = list(FRAGMENTOS)
    for fragmento_id in ids[: FRAGMENTOS_PARA_FINAL_3 - 1]:
        narrativa.registrar_fragmento(heroi, fragmento_id)
    assert not narrativa.final_3_liberado(heroi)
    narrativa.registrar_fragmento(heroi, ids[FRAGMENTOS_PARA_FINAL_3 - 1])
    assert narrativa.final_3_liberado(heroi)


def test_flashback_respeita_genero():
    ele = Jogador("A", genero="masculino")
    ela = Jogador("B", genero="feminino")
    assert "Arquiteto." in narrativa.texto_flashback(ele, "bastiao")[-1]
    assert "Arquiteta." in narrativa.texto_flashback(ela, "bastiao")[-1]


def test_obter_fragmento_mostra_flashback_so_na_primeira_vez(heroi, terminal_falso):
    _, saida = terminal_falso
    assert narrativa.obter_fragmento(heroi, "diario_guardas")
    assert any("jaleco cinza" in linha for linha in saida)
    saida.clear()
    assert not narrativa.obter_fragmento(heroi, "diario_guardas")
    assert saida == []


def test_fragmentos_sobrevivem_ao_save(heroi):
    narrativa.registrar_fragmento(heroi, "adaga_elara")
    copia = Jogador.from_dict(heroi.to_dict())
    assert narrativa.fragmentos_obtidos(copia) == ["adaga_elara"]


def test_save_antigo_sem_fragmentos(heroi):
    assert narrativa.fragmentos_obtidos(heroi) == []
    assert narrativa.total_fragmentos(heroi) == 0


# --- diálogo com perguntas limitadas ---


def perguntas_bastiao():
    return [
        {"id": "lugar", "texto": "Que lugar era aquele?", "resposta": "O Santuário Cinzento."},
        {"id": "elara", "texto": "Quem é Elara?", "resposta": ["Pesquisadora.", "Te soltou."]},
        {
            "id": "conhece",
            "texto": "Você me conhece?",
            "resposta": lambda h: "Seu rosto..." if not h.progresso.get("anel_obtido") else "O sinete!",
        },
        {"id": "familia", "texto": "Você tem família?", "resposta": "Nina.", "flag": "nome_nina"},
    ]


def test_dialogo_para_no_limite(heroi, terminal_falso):
    respostas, saida = terminal_falso
    respostas.extend(["4", "", "1", ""])
    feitas = narrativa.dialogo_limitado(heroi, "BASTIÃO", perguntas_bastiao(), 2, "Bastião")
    assert feitas == ["familia", "lugar"]
    assert heroi.progresso.get("nome_nina") is True
    assert "Bastião: Nina." in saida
    assert any("última pergunta" in linha for linha in saida)


def test_pergunta_feita_sai_da_lista(heroi, terminal_falso):
    respostas, saida = terminal_falso
    respostas.extend(["1", "", "1", ""])
    feitas = narrativa.dialogo_limitado(heroi, "B", perguntas_bastiao(), 2)
    assert feitas == ["lugar", "elara"]
    assert "Pesquisadora." in saida and "Te soltou." in saida
    assert "nome_nina" not in heroi.progresso


def test_resposta_dinamica_e_callback(heroi, terminal_falso):
    respostas, saida = terminal_falso
    heroi.progresso["anel_obtido"] = True
    restantes = []
    respostas.extend(["3", ""])
    narrativa.dialogo_limitado(
        heroi, "B", perguntas_bastiao(), 1, ao_perguntar=lambda h, r: restantes.append(r)
    )
    assert "O sinete!" in saida
    assert restantes == [0]


def test_limite_maior_que_perguntas(heroi, terminal_falso):
    respostas, _ = terminal_falso
    respostas.extend(["1", "", "1", ""])
    perguntas = perguntas_bastiao()[:2]
    assert narrativa.dialogo_limitado(heroi, "B", perguntas, 5) == ["lugar", "elara"]


# --- capítulo ---


def test_iniciar_capitulo(heroi, terminal_falso):
    _, saida = terminal_falso
    narrativa.iniciar_capitulo(heroi, 1, "A Floresta Obscura")
    assert heroi.progresso["capitulo"] == 1
    assert any("CAPÍTULO 1" in linha for linha in saida)
    assert any("A FLORESTA OBSCURA" in linha for linha in saida)
