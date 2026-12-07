from core.utils import escrever_texto
from core.menu import limpar_tela
from core.save import salvar_jogo
from core.habilidades import menu_arvore_habilidades
from core.dados import itens, moedas


def escolher_item_inventario(heroi, prompt):
    """Lista o inventário e devolve o item_id escolhido (None se vazio, cancelado ou inválido)."""
    lista = heroi.listar_inventario()
    if not lista:
        print("Seu inventário está vazio.")
        return None

    print("\n--- INVENTÁRIO ---")
    for i, (_, rotulo) in enumerate(lista):
        print(f"{i + 1}. {rotulo}")

    escolha = input(prompt).strip()
    if escolha == "0":
        return None
    if escolha.isdigit() and 1 <= int(escolha) <= len(lista):
        return lista[int(escolha) - 1][0]
    print("\nOpção de item inválida.")
    return None


def menu_personagem_livre(heroi, sala_atual):
    while True:
        limpar_tela()
        print("\n" + "=" * 45)
        print("                 ACAMPAMENTO / MENU           ")
        print("=" * 45)
        print("1. Abrir Inventário (Usar Item)")
        print("2. Verificar Status")
        print("3. Árvore de Habilidades")
        print("4. Salvar Jogo")
        print("5. Voltar à exploração")
        print("=" * 45)

        escolha = input("\nEscolha uma opção (1-5): ")

        if escolha == "1":
            limpar_tela()
            item_id = escolher_item_inventario(
                heroi, "\nEscolha o número do item (ou '0' para voltar): "
            )
            if item_id:
                escrever_texto("\n" + heroi.usar_item(item_id))
            input("\n(Pressione ENTER para continuar)")

        elif escolha == "2":
            limpar_tela()
            print("\n--- SEU STATUS ---")
            print(f"Nome: {heroi.nome} | Level: {heroi.level} ({heroi.xp}/{heroi.xp_necessario} XP)")
            print(f"Pontos de Habilidade: {heroi.pontos_habilidade}")
            print(f"HP: {heroi.vida}/{heroi.vida_maxima}")
            print(f"Ataque Total: {heroi.calcular_ataque()} | Defesa: {heroi.calcular_defesa()}")

            arma_nome = (
                itens.nome(heroi.arma_equipada) if heroi.arma_equipada else "Nenhuma"
            )
            armadura_nome = (
                itens.nome(heroi.armadura_equipada)
                if heroi.armadura_equipada
                else "Nenhuma"
            )
            print(f"Arma Equipada: {arma_nome}")
            print(f"Armadura Equipada: {armadura_nome}")
            print(f"Dinheiro: {moedas.formatar(heroi.dinheiro)}")
            input("\n(Pressione ENTER para voltar)")

        elif escolha == "3":
            limpar_tela()
            menu_arvore_habilidades(heroi)

        elif escolha == "4":
            limpar_tela()
            escrever_texto("Salvando o jogo...")
            if salvar_jogo(heroi, sala_atual):
                print("\nJogo salvo com sucesso!")
            else:
                print("\nNão foi possível gravar o arquivo de save.")
            input("\n(Pressione ENTER para voltar)")

        elif escolha == "5":
            break
