import json
import os
from pathlib import Path

import pytest

from core import save
from core.entidades import Jogador


@pytest.fixture
def arquivo_save(tmp_path, monkeypatch):
    caminho = tmp_path / "savegame.json"
    monkeypatch.setattr(save, "ARQUIVO_SAVE", str(caminho))
    monkeypatch.setattr(save, "slot_atual", 1)
    return caminho


def test_carregar_sem_arquivo_retorna_none(arquivo_save):
    assert save.carregar_jogo() == (None, None)


def test_salvar_e_carregar_ida_e_volta(arquivo_save):
    heroi = Jogador("Teste")
    heroi.ganhar_xp(50)
    heroi.adicionar_item("pocao_cura", 2)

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


# --- versão 2 e migração ---

FIXTURE_V1 = Path(__file__).parent / "fixtures" / "save_v1.json"
FIXTURE_V2 = Path(__file__).parent / "fixtures" / "save_v2.json"


def test_caminho_do_save_e_absoluto():
    assert os.path.isabs(save.ARQUIVO_SAVE)


def test_no_executavel_saves_ficam_ao_lado_do_exe(monkeypatch, tmp_path):
    exe = tmp_path / "ODespertar.exe"
    monkeypatch.setattr(save.sys, "frozen", True, raising=False)
    monkeypatch.setattr(save.sys, "executable", str(exe))
    assert save.pasta_do_jogo() == str(tmp_path)


def test_salvar_grava_versao_e_genero(arquivo_save):
    save.salvar_jogo(Jogador("Teste", genero="feminino"), "bifurcacao")
    dados = json.loads(arquivo_save.read_text(encoding="utf-8"))
    assert dados["versao"] == save.VERSAO_SAVE
    assert dados["heroi"]["genero"] == "feminino"


def test_genero_sobrevive_ida_e_volta(arquivo_save):
    save.salvar_jogo(Jogador("Teste", genero="feminino"), "bifurcacao")
    heroi, _ = save.carregar_jogo()
    assert heroi.genero == "feminino"


def test_migrar_v1_para_v2_converte_formatos():
    dados = json.loads(FIXTURE_V1.read_text(encoding="utf-8"))
    v2 = save.migrar_v1_para_v2(dados)
    heroi = v2["heroi"]
    assert v2["versao"] == 2
    assert v2["sala_atual"] == "acampamento"
    assert heroi["genero"] == "masculino"
    assert heroi["inventario"] == {"anel_emblema_apagado": 1, "pocao_cura": 1}
    assert heroi["arma_equipada"] == "espada_curta_ferro"
    assert heroi["armadura_equipada"] == "broquel_madeira"
    assert heroi["dinheiro"] == 25
    assert heroi["habilidades"] == ["golpe_pesado"]
    assert dados["heroi"]["dinheiro"] == {"cobre": 15, "prata": 1, "ouro": 0, "platina": 0}


def test_carregar_save_v1_real(arquivo_save):
    arquivo_save.write_text(FIXTURE_V1.read_text(encoding="utf-8"), encoding="utf-8")
    heroi, sala = save.carregar_jogo()
    assert sala == "acampamento"
    assert heroi.nome == "Kevnar"
    assert heroi.genero == "masculino"
    assert heroi.level == 2
    assert heroi.dinheiro == 25
    assert heroi.tem_item("anel_emblema_apagado")
    assert heroi.progresso["guardiao_morto"] is True


def test_save_v1_regravado_vira_versao_atual(arquivo_save):
    arquivo_save.write_text(FIXTURE_V1.read_text(encoding="utf-8"), encoding="utf-8")
    heroi, sala = save.carregar_jogo()
    assert heroi.equipamento == {
        "arma": "espada_curta_ferro",
        "armadura": "broquel_madeira",
        "acessorio": None,
    }
    save.salvar_jogo(heroi, sala)
    dados = json.loads(arquivo_save.read_text(encoding="utf-8"))
    assert dados["versao"] == save.VERSAO_SAVE
    recarregado, _ = save.carregar_jogo()
    assert recarregado.to_dict() == heroi.to_dict()


def test_migrar_v2_para_v3_cria_slots():
    dados = json.loads(FIXTURE_V2.read_text(encoding="utf-8"))
    v3 = save.migrar_v2_para_v3(dados)
    heroi = v3["heroi"]
    assert v3["versao"] == 3
    assert v3["sala_atual"] == "floresta"
    assert heroi["equipamento"] == {
        "arma": "espada_curta_ferro",
        "armadura": "broquel_madeira",
        "acessorio": None,
    }
    assert "arma_equipada" not in heroi and "armadura_equipada" not in heroi
    assert heroi["inventario"] == dados["heroi"]["inventario"]


def test_carregar_save_v2_real(arquivo_save):
    arquivo_save.write_text(FIXTURE_V2.read_text(encoding="utf-8"), encoding="utf-8")
    heroi, sala = save.carregar_jogo()
    assert sala == "floresta"
    assert heroi.genero == "feminino"
    assert heroi.calcular_ataque() == 9 + 15
    assert heroi.calcular_defesa() == 2
    assert heroi.mana_maxima == 70
    assert heroi.tem_item("anel_emblema_apagado")
    assert heroi.habilidades == ["golpe_pesado", "chama_sombria"]


def test_migrar_save_atual_nao_altera():
    dados = {
        "versao": save.VERSAO_SAVE,
        "heroi": Jogador("Teste").to_dict(),
        "sala_atual": "floresta",
    }
    assert save.migrar(dados) == dados


@pytest.mark.parametrize("versao", [99, "2", None])
def test_versao_desconhecida_levanta_erro(arquivo_save, versao):
    dados = {"versao": versao, "heroi": Jogador("Teste").to_dict()}
    arquivo_save.write_text(json.dumps(dados), encoding="utf-8")
    with pytest.raises(save.SaveCorrompidoError):
        save.carregar_jogo()

# --- espaços de save ---


def test_espaco_1_e_o_arquivo_de_sempre(arquivo_save):
    assert save.arquivo_save(1) == str(arquivo_save)
    assert save.arquivo_save(2) == str(arquivo_save.with_name("savegame_2.json"))


def test_espacos_sao_independentes(arquivo_save):
    save.salvar_jogo(Jogador("Ana"), "floresta", slot=2)
    assert save.carregar_jogo(1) == (None, None)
    heroi, sala = save.carregar_jogo(2)
    assert (heroi.nome, sala) == ("Ana", "floresta")


def test_usar_slot_muda_o_padrao(arquivo_save):
    save.usar_slot(3)
    save.salvar_jogo(Jogador("Bia"), "cabana")
    assert save.slot_ocupado(3) and not save.slot_ocupado(1)
    assert save.carregar_jogo()[0].nome == "Bia"


def test_usar_slot_invalido():
    with pytest.raises(ValueError):
        save.usar_slot(4)


def test_descrever_slot(arquivo_save):
    assert save.descrever_slot(1) == "Vazio"
    heroi = Jogador("Ana")
    save.salvar_jogo(heroi, "bifurcacao", slot=1)
    assert save.descrever_slot(1) == "Ana | Nível 1 | Prólogo"
    heroi.progresso["capitulo"] = 1
    save.salvar_jogo(heroi, "bosque", slot=1)
    assert save.descrever_slot(1) == "Ana | Nível 1 | Capítulo 1"
    arquivo_save.with_name("savegame_2.json").write_text("{quebrado", encoding="utf-8")
    assert save.descrever_slot(2) == "Arquivo corrompido"
