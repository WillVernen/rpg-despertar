import json

import pytest

from core import save
from core.entidades import Jogador


@pytest.fixture
def arquivo_save(tmp_path, monkeypatch):
    caminho = tmp_path / "savegame.json"
    monkeypatch.setattr(save, "ARQUIVO_SAVE", str(caminho))
    return caminho


def test_carregar_sem_arquivo_retorna_none(arquivo_save):
    assert save.carregar_jogo() == (None, None)


def test_salvar_e_carregar_ida_e_volta(arquivo_save):
    heroi = Jogador("Teste")
    heroi.ganhar_xp(50)
    heroi.inventario = [{"nome": "Poção", "tipo": "cura", "valor": 30}]

    assert save.salvar_jogo(heroi, "floresta")
    carregado, sala = save.carregar_jogo()
    assert sala == "floresta"
    assert carregado.to_dict() == heroi.to_dict()


def test_carregar_sem_sala_usa_padrao(arquivo_save):
    arquivo_save.write_text(
        json.dumps({"heroi": Jogador("Teste").to_dict()}), encoding="utf-8"
    )
    _, sala = save.carregar_jogo()
    assert sala == "bifurcacao"


@pytest.mark.parametrize(
    "conteudo",
    [
        "{isto não é json",
        "",
        json.dumps({"sala_atual": "bifurcacao"}),
        json.dumps({"heroi": {"nome": "Sem level"}}),
        json.dumps([1, 2, 3]),
    ],
)
def test_carregar_save_corrompido_levanta_erro(arquivo_save, conteudo):
    arquivo_save.write_text(conteudo, encoding="utf-8")
    with pytest.raises(save.SaveCorrompidoError):
        save.carregar_jogo()


def test_salvar_em_caminho_invalido_retorna_false(tmp_path, monkeypatch):
    monkeypatch.setattr(save, "ARQUIVO_SAVE", str(tmp_path / "nao_existe" / "s.json"))
    assert not save.salvar_jogo(Jogador("Teste"), "bifurcacao")
