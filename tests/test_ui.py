import pytest

from core import ui
from core.entidades import Jogador


@pytest.fixture
def terminal_falso():
    """Injeta entrada roteirizada e captura a saída; restaura no fim."""
    respostas = []
    saida = []

    def entrada(prompt=""):
        saida.append(prompt)
        return respostas.pop(0)

    ui.configurar_io(entrada=entrada, saida=saida.append)
    yield respostas, saida
    ui.configurar_io()


def test_narrar_sai_inteiro_com_io_injetado(terminal_falso):
    _, saida = terminal_falso
    ui.narrar("Olá, viajante.")
    assert saida == ["Olá, viajante."]


def test_escolher_devolve_chave_valida(terminal_falso):
    respostas, saida = terminal_falso
    respostas.append("2")
    assert ui.escolher("MENU", {"1": "A", "2": "B"}) == "2"
    assert "1. A" in saida and "2. B" in saida
    assert any("MENU" in linha for linha in saida)


def test_escolher_repete_ate_opcao_valida(terminal_falso):
    respostas, saida = terminal_falso
    respostas.extend(["9", "x", " 1 "])
    resultado = ui.escolher(None, [("1", "Sim"), ("0", "Não")], msg_invalida="Nope")
    assert resultado == "1"
    assert saida.count("Nope") == 2


def test_pausar_consome_uma_entrada(terminal_falso):
    respostas, _ = terminal_falso
    respostas.extend(["", "sobra"])
    ui.pausar()
    assert respostas == ["sobra"]


def test_ler_remove_espacos(terminal_falso):
    respostas, _ = terminal_falso
    respostas.append("  Ana  ")
    assert ui.ler("Nome: ") == "Ana"


def test_limpar_nao_chama_terminal_com_io_injetado(terminal_falso, monkeypatch):
    chamadas = []
    monkeypatch.setattr(ui.os, "system", chamadas.append)
    ui.limpar()
    assert chamadas == []


def test_cabecalho_centraliza_titulo(terminal_falso):
    _, saida = terminal_falso
    ui.cabecalho("TURNO 1")
    assert saida[0] == saida[2] == "=" * ui.LARGURA
    assert saida[1].strip() == "TURNO 1"


def test_g_masculino_por_padrao():
    heroi = Jogador("Teste")
    assert ui.g(heroi, "o Arquiteto", "a Arquiteta") == "o Arquiteto"


def test_g_feminino():
    heroi = Jogador("Teste")
    heroi.genero = "feminino"
    assert ui.g(heroi, "o Arquiteto", "a Arquiteta") == "a Arquiteta"

# --- cores e arte ---


def test_cor_some_com_io_injetado(terminal_falso):
    assert ui.cor("Olá", "perigo") == "Olá"


def test_cor_no_terminal(monkeypatch):
    monkeypatch.setattr(ui, "_terminal", True)
    monkeypatch.setattr(ui, "_suporta_cores", True)
    monkeypatch.setattr(ui, "_cores", True)
    assert ui.cor("Olá", "perigo") == f"{ui.ESTILOS['perigo']}Olá{ui.RESET}"
    assert ui.cor("Olá", "inexistente") == "Olá"
    ui.definir_cores(False)
    assert ui.cor("Olá", "perigo") == "Olá"


def test_cor_vida_escolhe_estilo(monkeypatch):
    monkeypatch.setattr(ui, "_terminal", True)
    monkeypatch.setattr(ui, "_suporta_cores", True)
    monkeypatch.setattr(ui, "_cores", True)
    assert ui.cor_vida(40, 50).startswith(ui.ESTILOS["sucesso"])
    assert ui.cor_vida(20, 50).startswith(ui.ESTILOS["aviso"])
    assert ui.cor_vida(5, 50).startswith(ui.ESTILOS["perigo"])


def test_mostrar_arte_centraliza_o_bloco(terminal_falso):
    _, saida = terminal_falso
    ui.mostrar_arte(["ab", "abcd"])
    margem = (ui.LARGURA - 4) // 2
    assert saida == [" " * margem + "ab", " " * margem + "abcd"]
