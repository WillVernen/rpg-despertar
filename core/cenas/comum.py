from core import ui
from core.combate import mostrar_status
from core import save
from core.save import salvar_jogo
from core.habilidades import menu_arvore_habilidades
from core.dados import itens


def escolher_item_inventario(heroi, prompt):
    """Lista o inventário e devolve o item_id escolhido (None se vazio, cancelado ou inválido)."""
    lista = heroi.listar_inventario()
    if not lista:
        ui.mostrar("Seu inventário está vazio.")
        return None

    ui.mostrar("\n--- INVENTÁRIO ---")
    for i, (_, rotulo) in enumerate(lista):
        ui.mostrar(f"{i + 1}. {rotulo}")

    escolha = ui.ler(prompt)
    if escolha == "0":
        return None
    if escolha.isdigit() and 1 <= int(escolha) <= len(lista):
        return lista[int(escolha) - 1][0]
    ui.mostrar("\nOpção de item inválida.")
    return None


def usar_ou_equipar(heroi, item_id):
    """Consumível é usado; equipamento vai para o slot. Devolve a mensagem."""
    if itens.ITENS[item_id]["tipo"] == "equipamento":
        anterior = heroi.equipar(item_id)
        mensagem = f"Você equipa {itens.nome(item_id)}."
        if anterior:
            mensagem += f" {itens.nome(anterior)} volta para a mochila."
        return mensagem
    return heroi.usar_item(item_id)


def menu_equipamento(heroi):
    while True:
        ui.limpar()
        opcoes = {}
        for i, (slot, rotulo) in enumerate(itens.SLOTS.items(), start=1):
            item_id = heroi.equipado(slot)
            if item_id:
                texto = f"{itens.nome(item_id)} ({itens.descricao(item_id, heroi.progresso)})"
            else:
                texto = "(vazio)"
            opcoes[str(i)] = f"{rotulo}: {texto}"
        opcoes["0"] = "Voltar"
        escolha = ui.escolher(
            "EQUIPAMENTO", opcoes, prompt="Escolha um slot para desequipar (ou 0): "
        )
        if escolha == "0":
            return
        slot = list(itens.SLOTS)[int(escolha) - 1]
        item_id = heroi.desequipar(slot)
        if item_id:
            ui.mostrar(f"\n{itens.nome(item_id)} volta para a mochila.")
        else:
            ui.mostrar("\nNão há nada equipado aí.")
        ui.pausar()


def menu_personagem_livre(heroi, sala_atual):
    while True:
        ui.limpar()
        escolha = ui.escolher(
            "ACAMPAMENTO / MENU",
            {
                "1": "Abrir Inventário (Usar / Equipar)",
                "2": "Equipamento",
                "3": "Verificar Status",
                "4": "Árvore de Habilidades",
                "5": "Salvar Jogo",
                "6": "Voltar à exploração",
            },
            prompt="Escolha uma opção (1-6): ",
        )

        if escolha == "1":
            ui.limpar()
            item_id = escolher_item_inventario(
                heroi, "\nEscolha o número do item (ou '0' para voltar): "
            )
            if item_id:
                ui.narrar("\n" + usar_ou_equipar(heroi, item_id))
            ui.pausar()

        elif escolha == "2":
            menu_equipamento(heroi)

        elif escolha == "3":
            ui.limpar()
            mostrar_status(heroi)
            ui.pausar("(Pressione ENTER para voltar)")

        elif escolha == "4":
            menu_arvore_habilidades(heroi)

        elif escolha == "5":
            ui.limpar()
            ui.narrar("Salvando o jogo...")
            if salvar_jogo(heroi, sala_atual):
                ui.mostrar(ui.cor(f"\nJogo salvo no Espaço {save.slot_atual}!", "sucesso"))
            else:
                ui.mostrar("\nNão foi possível gravar o arquivo de save.")
            ui.pausar("(Pressione ENTER para voltar)")

        elif escolha == "6":
            break
