import pytest

from core import ui
from core.cenas import bosque
from core.entidades import Jogador
from core.narrativa import tem_fragmento


@pytest.fixture(autouse=True)
def isolado(monkeypatch):
    """Sem espera e sem gravar no savegame.json de verdade."""
    salvos = []
    monkeypatch.setattr("time.sleep", lambda _: None)
    monkeypatch.setattr(bosque, "salvar_jogo", lambda heroi, sala: salvos.append(sala) or True)
    yield salvos
    ui.configurar_io()


def lutas(monkeypatch, resultado="vitoria"):
    """Substitui o combate e devolve a lista dos inimigos enfrentados."""
    enfrentados = []

    def combate(heroi, inimigo):
        enfrentados.append(inimigo.nome)
        return resultado

    monkeypatch.setattr(bosque, "iniciar_combate", combate)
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


def test_sem_mapa_enfrenta_espectro_e_cacador(monkeypatch):
    enfrentados = lutas(monkeypatch)
    heroi = Jogador("Rui")
    heroi.progresso["bastiao"] = "pocao"
    roteiro("1", "1")
    assert bosque.cena_bosque(heroi) == "fogueira_elara"
    assert enfrentados == ["Espectro da Névoa", "Caçador Corrompido"]
    assert heroi.dinheiro == 30
    assert heroi.inventario == {"pocao_cura": 1}


def test_mapa_evita_o_cacador_e_abre_o_bau(monkeypatch):
    enfrentados = lutas(monkeypatch)
    heroi = Jogador("Ana", "feminino")
    heroi.progresso["bastiao"] = "misericordia"
    heroi.adicionar_item("mapa_bosque")
    roteiro("1", "1")
    assert bosque.cena_bosque(heroi) == "fogueira_elara"
    assert enfrentados == ["Espectro da Névoa"]
    assert heroi.inventario["pocao_mana"] == 2
    assert heroi.dinheiro == 0


def test_abandonado_enfrenta_o_oco_e_ganha_a_couraca(monkeypatch):
    enfrentados = lutas(monkeypatch)
    heroi = Jogador("Rui")
    heroi.progresso["bastiao"] = "abandonado"
    saida = roteiro("1", "1", "1")
    assert bosque.cena_bosque(heroi) == "fogueira_elara"
    assert enfrentados[-1] == "Bastião, o Oco"
    assert heroi.tem_item("couraca_guarda")
    assert "você me deixou" in texto(saida)


@pytest.mark.parametrize("resultado, sala", [("fuga", "floresta_inicio"), ("derrota", "derrota")])
def test_luta_nao_vencida_nao_marca_a_etapa(monkeypatch, resultado, sala):
    lutas(monkeypatch, resultado)
    heroi = Jogador("Rui")
    roteiro("1")
    assert bosque.cena_bosque(heroi) == sala
    assert "espectro_derrotado" not in heroi.progresso
    assert heroi.xp == 0


def test_voltar_retoma_da_etapa_pendente(monkeypatch):
    enfrentados = lutas(monkeypatch)
    heroi = Jogador("Rui")
    heroi.progresso["espectro_derrotado"] = True
    roteiro("1")
    assert bosque.cena_bosque(heroi) == "fogueira_elara"
    assert enfrentados == ["Caçador Corrompido"]


def test_fogueira_da_marco_uma_vez_descansa_e_salva(isolado):
    heroi = Jogador("Rui")
    heroi.receber_dano(40)
    roteiro("1", "5")
    assert bosque.cena_fogueira_elara(heroi) == "ponte"
    assert heroi.xp == bosque.XP_FOGUEIRA
    assert heroi.inventario["pocao_cura"] == 1
    assert heroi.vida == heroi.vida_maxima
    assert isolado == ["fogueira_elara", "fogueira_elara"]

    roteiro("5")
    bosque.cena_fogueira_elara(heroi)
    assert heroi.xp == bosque.XP_FOGUEIRA
    assert heroi.inventario["pocao_cura"] == 1


def test_adaga_da_o_fragmento_4():
    heroi = Jogador("Ana", "feminino")
    saida = roteiro("3", "3", "5")
    bosque.cena_fogueira_elara(heroi)
    assert tem_fragmento(heroi, "adaga_elara")
    assert texto(saida).count("use isto para me lembrar") == 1


def test_bosque_ja_atravessado_vai_direto_para_a_fogueira():
    heroi = Jogador("Rui")
    heroi.progresso["fogueira_alcancada"] = True
    roteiro()
    assert bosque.cena_bosque(heroi) == "fogueira_elara"
