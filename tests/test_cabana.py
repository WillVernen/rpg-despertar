import pytest

from core import loja, ui
from core.cenas import cabana
from core.entidades import Jogador
from core.narrativa import tem_fragmento


@pytest.fixture(autouse=True)
def sem_espera(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda _: None)
    yield
    ui.configurar_io()


def roteiro(*respostas):
    """Injeta as respostas do jogador (pausas respondem vazio) e devolve a saída."""
    fila = list(respostas)
    saida = []

    def entrada(prompt=""):
        saida.append(prompt)
        return "" if "ENTER" in prompt else fila.pop(0)

    ui.configurar_io(entrada, saida.append)
    return saida


def texto(saida):
    return "\n".join(str(linha) for linha in saida)


def test_misericordia_da_amuleto_mapa_fragmento_e_marco():
    heroi = Jogador("Ana", "feminino")
    # entrar, "lugar", "elara", misericórdia
    saida = roteiro("1", "1", "1", "1")
    assert cabana.cena_cabana(heroi) == "bosque"
    assert heroi.progresso["bastiao"] == "misericordia"
    assert heroi.progresso["cabana_concluida"]
    assert not loja.colecionador_presente(heroi)
    for item_id in ("chave_ferro", "amuleto_vigia", "mapa_bosque"):
        assert heroi.tem_item(item_id)
    assert tem_fragmento(heroi, "bastiao")
    assert (heroi.level, heroi.xp) == (2, 30)
    assert "a fugitiva. A #402" in texto(saida)
    assert texto(saida).count("O Arconte nunca deixa") == 1
    assert "nome_nina" not in heroi.progresso


def test_pocao_gasta_a_pocao_e_entrega_oleo():
    heroi = Jogador("Rui")
    heroi.adicionar_item("pocao_cura")
    # entrar, "família", "conhece", poção
    roteiro("1", "4", "3", "2")
    cabana.cena_cabana(heroi)
    assert heroi.progresso["bastiao"] == "pocao"
    assert heroi.progresso["nome_nina"]
    assert not heroi.tem_item("pocao_cura")
    assert heroi.inventario["oleo_solar"] == 1
    assert not tem_fragmento(heroi, "bastiao")


def test_sem_pocao_a_opcao_nao_aparece():
    heroi = Jogador("Rui")
    saida = roteiro("1", "1", "1", "2")
    cabana.cena_cabana(heroi)
    assert "Gastar 1 Poção" not in texto(saida)
    assert heroi.progresso["bastiao"] == "abandonado"
    assert not heroi.tem_item("amuleto_vigia")


def test_anel_guardado_e_revelado_na_abertura():
    heroi = Jogador("Ana", "feminino")
    heroi.adicionar_item("anel_emblema_apagado")
    saida = roteiro("1", "3", "1", "2")
    cabana.cena_cabana(heroi)
    assert heroi.progresso["anel_revelado"]
    assert "Vigilantes do Farol" in texto(saida)


@pytest.mark.parametrize("escolha, ficou", [("1", False), ("2", True)])
def test_anel_vendido_permite_descartar_a_ficha(escolha, ficou):
    heroi = Jogador("Rui")
    heroi.adicionar_item("anel_emblema_apagado")
    loja.vender_anel(heroi)
    roteiro("1", escolha, "1", "1", "2")
    cabana.cena_cabana(heroi)
    assert heroi.tem_item("ficha_cobre") is ficou
    assert heroi.progresso["sombras_alertadas"]
    assert "anel_revelado" not in heroi.progresso


def test_voltar_antes_de_entrar_nao_conclui():
    heroi = Jogador("Rui")
    roteiro("3")
    assert cabana.cena_cabana(heroi) == "trilha_lobos"
    assert "cabana_concluida" not in heroi.progresso


def test_cabana_concluida_nao_repete():
    heroi = Jogador("Rui")
    heroi.progresso["cabana_concluida"] = True
    roteiro()
    assert cabana.cena_cabana(heroi) == "bosque"
    assert heroi.xp == 0
