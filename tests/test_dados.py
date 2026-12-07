import re

from core.dados.habilidades import HABILIDADES
from core.dados.inimigos import INIMIGOS, criar_inimigo
from core.dados.itens import ITENS

ID_VALIDO = re.compile(r"^[a-z0-9_]+$")


def test_ids_sao_estaveis_em_snake_case():
    for catalogo in (ITENS, HABILIDADES, INIMIGOS):
        for chave in catalogo:
            assert ID_VALIDO.match(chave), chave


def test_itens_tem_campos_do_tipo():
    for item_id, item in ITENS.items():
        assert item["nome"], item_id
        if item["tipo"] == "cura":
            assert item["valor"] > 0
        if item["tipo"] in ("arma", "armadura"):
            assert "bonus" in item


def test_criar_inimigo_devolve_instancia_nova():
    a = criar_inimigo("lobo_corrompido")
    b = criar_inimigo("lobo_corrompido")
    a.receber_dano(10)
    assert b.vida == b.vida_maxima == 55
    assert a.nome_conhecido
    assert not criar_inimigo("esqueleto").nome_conhecido
