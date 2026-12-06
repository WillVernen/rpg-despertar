import sys
import time
from core.menu import menu_principal, limpar_tela
from core.historia import introducao
from core.entidades import Jogador, Inimigo
from core.combate import iniciar_combate
from core.utils import escrever_texto
from core.exploracao import iniciar_exploracao
from core.save import carregar_jogo, SaveCorrompidoError


def tela_game_over():
    print("\n====================")
    print("     GAME OVER      ")
    print("====================")
    input("\nPressione ENTER para voltar ao Menu Principal.")


def explorar(heroi, sala_inicial="bifurcacao"):
    """Roda a exploração e mostra o Game Over se o herói morrer."""
    resultado = iniciar_exploracao(heroi, sala_inicial=sala_inicial)
    if resultado == "derrota":
        tela_game_over()


def iniciar_jogo():
    rodando = True

    while rodando:
        estado_atual = menu_principal()

        if estado_atual == "novo_jogo":
            limpar_tela()
            print("Iniciando uma nova jornada...")
            pular = input("\nPular a introdução? (s/N): ").strip().lower() == "s"
            limpar_tela()
            nome_personagem = introducao(pular=pular)
            heroi = Jogador(nome=nome_personagem)
            heroi.equipar_arma("Viga de Madeira", 10)

            # 4. Instancia o Inimigo
            esqueleto = Inimigo(
                nome="Esqueleto",
                level=1,
                vida_maxima=50,
                ataque_base=10,
                defesa_base=0,
                xp_recompensa=50,
                msg_derrota="Com um último golpe, a criatura se desfaz em uma pilha de ossos.",
            )

            # (O próximo passo será chamar a função de Combate aqui)
            limpar_tela()
            print(
                f"\n{heroi.nome} está pronto para a batalha com HP {heroi.vida}/{heroi.vida_maxima} e Ataque {heroi.calcular_ataque()}!"
            )
            print("Uma figura sombria apareceu!")
            input("\n(Pressione ENTER para continuar...)")

            # Inicia o combate com a flag de tutorial ativada (não pode fugir)
            resultado = iniciar_combate(heroi, esqueleto, batalha_tutorial=True)

            if resultado == "vitoria":
                limpar_tela()
                escrever_texto(
                    "Você respira ofegante. O perigo imediato passou, mas a dor dos ferimentos é real."
                )
                time.sleep(1)
                escrever_texto(
                    "\nVasculhando os restos da criatura, você nota algo brilhando no meio dos ossos."
                )
                escrever_texto(
                    "É uma pequena garrafinha de vidro contendo um líquido avermelhado. O rótulo desgastado diz: 'Poção de Cura'."
                )
                escrever_texto(
                    "Você também encontra uma pequena bolsa de couro surrada presa à cintura do que sobrou da criatura."
                )
                escrever_texto("Dentro dela, algumas peças de cobre tilintam.")

                # Adicionando os itens ao inventário do jogador (Dicionários são ótimos para organizar os dados do item)
                heroi.inventario.append(
                    {"nome": "Poção de Cura", "tipo": "cura", "valor": 50}
                )
                heroi.adicionar_dinheiro("cobre", 15)  # Adiciona 15 PC à carteira

                # NOVO: Imprime o que recebeu e distribui XP
                print("\nVocê adquiriu [1 Poção de Cura] e [15 Peças de Cobre]!")

                mensagens_xp = heroi.ganhar_xp(esqueleto.xp_recompensa)
                for msg in mensagens_xp:
                    print(f"{msg}")

                input("\n(Pressione ENTER para continuar a exploração...)")

                explorar(heroi)

            elif resultado == "derrota":
                tela_game_over()

        elif estado_atual == "carregar_jogo":
            limpar_tela()
            print("Procurando arquivos de save...")
            try:
                heroi_salvo, sala_salva = carregar_jogo()
            except SaveCorrompidoError:
                print("\nO arquivo de save está corrompido e não pôde ser carregado.")
                print("Comece um novo jogo e salve novamente para substituí-lo.")
                input("\n(Pressione ENTER para voltar ao menu)")
                continue

            if heroi_salvo:
                print(f"\nSave encontrado! Bem-vindo de volta, {heroi_salvo.nome}.")
                print(
                    f"Status: Nível {heroi_salvo.level} | HP: {heroi_salvo.vida}/{heroi_salvo.vida_maxima}"
                )
                input("\n(Pressione ENTER para continuar sua jornada...)")

                explorar(heroi_salvo, sala_inicial=sala_salva)
            else:
                print("\nNenhum jogo salvo foi encontrado.")
                input("\n(Pressione ENTER para voltar ao menu)")

        elif estado_atual == "sair":
            limpar_tela()
            print("Obrigado por jogar. Até a próxima!")
            rodando = False


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    iniciar_jogo()
