"""Árvore de habilidades: regras de aprendizado (puras) e o menu."""

from core import ui
from core.dados.habilidades import HABILIDADES, RAMOS, custo_ph, do_ramo


def motivo_bloqueio(heroi, hab_id):
    """Por que o herói não pode aprender a habilidade agora (None se pode)."""
    hab = HABILIDADES[hab_id]
    if hab_id in heroi.habilidades:
        return "Você já domina esta habilidade."
    requisito = hab["requisito"]
    if requisito and requisito not in heroi.habilidades:
        return f"Requer {HABILIDADES[requisito]['nome']}."
    if heroi.pontos_habilidade < custo_ph(hab_id):
        return f"Requer {custo_ph(hab_id)} PH. Suba de nível para ganhar mais."
    return None


def aprender(heroi, hab_id):
    """Gasta os PH e aprende. Devolve True se aprendeu."""
    if motivo_bloqueio(heroi, hab_id):
        return False
    heroi.pontos_habilidade -= custo_ph(hab_id)
    heroi.habilidades.append(hab_id)
    return True


def _rotulo(heroi, hab_id):
    hab = HABILIDADES[hab_id]
    if hab_id in heroi.habilidades:
        situacao = "[APRENDIDA]"
    elif hab["requisito"] and hab["requisito"] not in heroi.habilidades:
        situacao = "[BLOQUEADA]"
    else:
        situacao = f"[{custo_ph(hab_id)} PH]"
    return f"{'  ' * (hab['nivel'] - 1)}{hab['nome']} ({hab['custo_mp']} MP) {situacao}"


def menu_arvore_habilidades(heroi):
    while True:
        ui.limpar()
        ui.cabecalho("ÁRVORE DE HABILIDADES")
        ui.mostrar(f" PH disponíveis: {heroi.pontos_habilidade}")
        ui.mostrar(f" {heroi.nome} | Level: {heroi.level} | MP: {heroi.mana}/{heroi.mana_maxima}")

        opcoes = {}
        for ramo_id, ramo in RAMOS.items():
            ui.mostrar(f"\n{ramo['nome'].upper()}: {ramo['descricao']}")
            for hab_id in do_ramo(ramo_id):
                chave = str(len(opcoes) + 1)
                opcoes[chave] = hab_id
                ui.mostrar(f"{chave}. {_rotulo(heroi, hab_id)}")
        ui.mostrar("0. Voltar")
        ui.separador()

        escolha = ui.ler("\nNúmero da habilidade para ver detalhes (ou 0): ")
        if escolha == "0":
            return
        if escolha not in opcoes:
            ui.mostrar("Opção inválida.")
            ui.pausar()
            continue
        _detalhar(heroi, opcoes[escolha])


def _detalhar(heroi, hab_id):
    hab = HABILIDADES[hab_id]
    ui.limpar()
    ui.cabecalho(hab["nome"].upper())
    ui.mostrar(f"Ramo: {RAMOS[hab['ramo']]['nome']} (nível {hab['nivel']})")
    ui.mostrar(f"Custo de conjuração: {hab['custo_mp']} MP | Custo para aprender: {custo_ph(hab_id)} PH")
    ui.mostrar(f"Descrição: {hab['descricao']}")
    ui.separador()

    motivo = motivo_bloqueio(heroi, hab_id)
    if motivo:
        ui.mostrar(f"\n{motivo}")
    elif ui.ler(f"\nGastar {custo_ph(hab_id)} PH para aprender? (s/n): ").lower() == "s":
        aprender(heroi, hab_id)
        ui.mostrar(f"\nVocê aprendeu {hab['nome']}!")
    ui.pausar()
