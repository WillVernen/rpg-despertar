"""
Combate por turnos.

- `regras`: contas puras (dano, crítico, afinidades, habilidades, status, ações do inimigo).
- `roteiro`: regras das lutas do roteiro (modificadores por flag, eventos por turno, fuga).
- `luta`: a luta interativa (`iniciar_combate`) e `mostrar_status`.

Tudo é reexportado aqui: importe de `core.combate`.
"""

from core.combate.luta import ACOES_COMBATE, iniciar_combate, mostrar_status
from core.combate.regras import (
    ATRIBUTOS,
    ELEMENTOS,
    MANA_DEFENDER,
    MULT_CRITICO,
    REDUCAO_DEFENDER,
    SANGRAMENTO_FRACAO,
    VARIACAO_DANO,
    acoes_do_inimigo,
    afinidade,
    aplicar_status,
    defender,
    escolher_acao_inimigo,
    executar_acao_inimigo,
    fraquezas_e_resistencias,
    golpear,
    perde_a_vez,
    resolver_turno_inimigo,
    rolar_dano,
    roubar,
    sangrar,
    usar_habilidade,
    usar_item_de_dano,
    valor_habilidade,
)
from core.combate.roteiro import (
    EFEITOS_EVENTO,
    aplicar_modificadores,
    avisos_do_turno,
    encerrar_rodada,
    iniciar_turno,
    inimigo_foge,
)
