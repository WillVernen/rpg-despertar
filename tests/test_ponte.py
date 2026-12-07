import pytest

from core import ui
from core.cenas import CENAS, ponte
from core.entidades import Jogador
from core.narrativa import tem_fragmento


@pytest.fixture(autouse=True)
def isolado(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda _: None)
    yield
    ui.configurar_io()


def lutas(monkeypatch, resultado="vitoria"):
    enfrentados = []

    def combate(heroi, inimigo):
        enfrentados.append(inimigo.nome)
        return resultado

    monkeypatch.setattr(ponte, "iniciar_combate", combate)
    return enfrentados


def roteiro(*respostas):
    fila = list(respostas)
    saida = []

    def entrada(prompt=""):
        saida.append(prompt)
        return "" if "ENTER" in prompt else fila.pop(0)

    ui.configurar_io(entrada, saida.append)
    return saida


def texto(saida):
    return "\n".join(str(linha) for linha in saida)


def test_ponte_esta_registrada():
    assert CENAS["ponte"] is ponte.cena_ponte
    assert CENAS["fim_capitulo_1"] is ponte.cena_fim_capitulo_1


def test_arconte_chama_pelo_nome_e_respeita_o_genero(monkeypatch):
    lutas(monkeypatch)
    heroi = Jogador("Lia")
    heroi.genero = "feminino"
    saida = roteiro("2", "3")  # "Quem é você?", depois volta à fogueira
    assert ponte.cena_ponte(heroi) == "fogueira_elara"
    escrito = texto(saida)
    assert "Lia. Você sempre foi a mais teimosa das minhas alunas." in escrito
    assert "Heitor, ela é seu." in escrito
    assert "Traidora?" in escrito
    assert "Colecionador foi pontual" not in escrito
    assert heroi.progresso["resposta_arconte"] == "quem"
    assert heroi.progresso["arconte_visto"]


def test_sombras_alertadas_muda_a_fala_do_arconte(monkeypatch):
    lutas(monkeypatch)
    heroi = Jogador("Rui")
    heroi.progresso["sombras_alertadas"] = True
    saida = roteiro("3", "3")
    ponte.cena_ponte(heroi)
    escrito = texto(saida)
    assert "Colecionador foi pontual" in escrito
    assert "o mais teimoso dos meus alunos" in escrito
    assert "Traidor?" in escrito
    assert heroi.progresso["resposta_arconte"] == "silencio"


def test_vitoria_ouvindo_heitor_da_o_fragmento_e_fecha_o_capitulo(monkeypatch):
    enfrentados = lutas(monkeypatch)
    heroi = Jogador("Rui")
    roteiro("1", "1", "2")  # responde, enfrenta, ouve
    assert ponte.cena_ponte(heroi) == "fim_capitulo_1"
    assert enfrentados == ["Heitor Cinzalume"]
    progresso = heroi.progresso
    assert progresso["heitor_derrotado"] and progresso["ouviu_heitor"]
    assert progresso["capitulo_1_concluido"]
    assert tem_fragmento(heroi, "palavras_heitor")
    assert heroi.dinheiro == ponte.OURO_HEITOR
    assert heroi.tem_item("chave_base_farol") and heroi.tem_item("espada_longa_aco")
    assert heroi.xp > 0 or heroi.level > 1


def test_acabar_com_heitor_nao_da_o_fragmento(monkeypatch):
    lutas(monkeypatch)
    heroi = Jogador("Rui")
    roteiro("1", "1", "1")
    assert ponte.cena_ponte(heroi) == "fim_capitulo_1"
    assert "ouviu_heitor" not in heroi.progresso
    assert not tem_fragmento(heroi, "palavras_heitor")
    assert heroi.tem_item("espada_longa_aco")


def test_fugir_volta_a_fogueira_e_o_arconte_nao_se_repete(monkeypatch):
    lutas(monkeypatch, "fuga")
    heroi = Jogador("Rui")
    roteiro("1", "1")
    assert ponte.cena_ponte(heroi) == "fogueira_elara"
    assert "heitor_derrotado" not in heroi.progresso

    saida = roteiro("3")
    assert ponte.cena_ponte(heroi) == "fogueira_elara"
    assert "Arconte" not in texto(saida)


def test_derrota_para_heitor(monkeypatch):
    lutas(monkeypatch, "derrota")
    roteiro("1", "1")
    assert ponte.cena_ponte(Jogador("Rui")) == "derrota"


def test_ponte_depois_de_vencer_leva_ao_fim_do_capitulo():
    heroi = Jogador("Rui")
    heroi.progresso["heitor_derrotado"] = True
    assert ponte.cena_ponte(heroi) == "fim_capitulo_1"
    roteiro("2")
    assert ponte.cena_fim_capitulo_1(heroi) == "fim_de_jogo"
