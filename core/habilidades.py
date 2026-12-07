import time
from core.dados.habilidades import HABILIDADES
from core.menu import limpar_tela


def menu_arvore_habilidades(heroi):
    while True:
        limpar_tela()
        print("\n" + "=" * 50)
        print("              ÁRVORE DE HABILIDADES            ")
        print("=" * 50)
        print(f" Pontos de Habilidade (PH) Disponíveis: {heroi.pontos_habilidade}")
        print(
            f" {heroi.nome} | Level: {heroi.level} | MP: {heroi.mana}/{heroi.mana_maxima}"
        )
        print("=" * 50)
        print("Habilidades Aprendidas:")
        if not heroi.habilidades:
            print("- Nenhuma habilidade aprendida ainda.")
        else:
            for hab_id in heroi.habilidades:
                print(f"- {HABILIDADES[hab_id]['nome']}")
        print("=" * 50)

        chaves_habilidades = list(HABILIDADES)

        for i, hab_id in enumerate(chaves_habilidades):
            hab = HABILIDADES[hab_id]
            status = "[COMPRADA]" if hab_id in heroi.habilidades else "[Custo: 1 PH]"
            print(f"{i + 1}. {hab['nome']} ({hab['tipo'].upper()}) - {hab['custo_mp']} MP {status}")

        print(f"{len(chaves_habilidades) + 1}. Voltar")
        print("=" * 50)

        escolha = input(
            "\nDigite o número da habilidade para aprender/ver detalhes (ou voltar): "
        )

        if escolha.isdigit():
            indice = int(escolha) - 1

            # Se for a opção de voltar
            if indice == len(chaves_habilidades):
                break

            # Se for uma habilidade válida
            if 0 <= indice < len(chaves_habilidades):
                hab_id = chaves_habilidades[indice]
                detalhes = HABILIDADES[hab_id]
                nome_escolhido = detalhes["nome"]

                limpar_tela()
                print("\n" + "-" * 40)
                print(f" {nome_escolhido.upper()} ")
                print("-" * 40)
                print(f"Custo de Conjuração: {detalhes['custo_mp']} MP")
                print(f"Descrição: {detalhes['descricao']}")
                print("-" * 40)

                if hab_id in heroi.habilidades:
                    print("\nVocê já domina esta habilidade.")
                    input("\n(Pressione ENTER para voltar)")
                else:
                    if heroi.pontos_habilidade > 0:
                        confirma = input(
                            "\nDeseja gastar 1 PH para aprender esta habilidade? (s/n): "
                        ).lower()
                        if confirma == "s":
                            heroi.habilidades.append(hab_id)
                            heroi.pontos_habilidade -= 1
                            print(f"\nVocê aprendeu a habilidade {nome_escolhido}!")
                    else:
                        print(
                            "\nVocê não tem Pontos de Habilidade (PH) suficientes. Suba de nível para ganhar mais."
                        )
                    input("\n(Pressione ENTER para continuar)")
            else:
                print("Opção inválida.")
                time.sleep(1)
