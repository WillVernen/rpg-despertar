import re

from core.dados.habilidades import HABILIDADES, RAMOS, do_ramo
from core.dados.inimigos import INIMIGOS, criar_inimigo
from core.dados.itens import ATRIBUTOS_BONUS, ITENS, SLOTS

ID_VALIDO = re.compile(r"^[a-z0-9_]+$")


def test_ids_sao_estaveis_em_snake_case():
    for catalogo in (ITENS, HABILIDADES, INIMIGOS):
        for chave in catalogo:
            assert ID_VALIDO.match(chave), chave


def test_itens_tem_campos_do_tipo():
    for item_id, item in ITENS.items():
        assert item["nome"], item_id
        if item["tipo"] in ("cura", "mana"):
            assert item["valor"] > 0
        if item["tipo"] == "equipamento":
            assert item["slot"] in SLOTS, item_id
            bonus = dict(item["bonus"], **item.get("oculto", {}).get("bonus", {}))
            assert set(bonus) <= set(ATRIBUTOS_BONUS), item_id


def test_arvore_tem_3_ramos_de_3_niveis_encadeados():
    assert len(RAMOS) == 3
    for ramo_id in RAMOS:
        ids = do_ramo(ramo_id)
        assert [HABILIDADES[h]["nivel"] for h in ids] == [1, 2, 3]
        assert HABILIDADES[ids[0]]["requisito"] is None
        assert HABILIDADES[ids[1]]["requisito"] == ids[0]
        assert HABILIDADES[ids[2]]["requisito"] == ids[1]


def test_criar_inimigo_devolve_instancia_nova():
    a = criar_inimigo("lobo_corrompido")
    b = criar_inimigo("lobo_corrompido")
    a.receber_dano(10)
    assert b.vida == b.vida_maxima == 55
    assert a.nome_conhecido
    assert not criar_inimigo("esqueleto").nome_conhecido
