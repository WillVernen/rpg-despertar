import sys
import time
from core import ui
from core.menu import menu_principal
from core.historia import introducao
from core.entidades import Jogador
from core.dados.inimigos import criar_inimigo
from core.combate import iniciar_combate
from core.cenas import iniciar_exploracao
from core.save import carregar_jogo, SaveCorrompidoError


def tela_game_over():
    ui.mostrar("\n====================")
    ui.mostrar("     GAME OVER      ")
    ui.mostrar("====================")
    ui.ler("\nPressione ENTER para voltar ao Menu Principal.")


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
            ui.limpar()
            ui.mostrar("Iniciando uma nova jornada...")
            pular = ui.ler("\nPular a introdução? (s/N): ").strip().lower() == "s"
            ui.limpar()
            nome_personagem, genero = introducao(pular=pular)
            heroi = Jogador(nome=nome_personagem, genero=genero)
            heroi.equipar("viga_madeira")
            esqueleto = criar_inimigo("esqueleto")

            ui.limpar()
            ui.mostrar(
                f"\n{heroi.nome} está {ui.g(heroi, 'pronto', 'pronta')} para a batalha com HP {heroi.vida}/{heroi.vida_maxima} e Ataque {heroi.calcular_ataque()}!"
            )
            ui.mostrar("Uma figura sombria apareceu!")
            ui.pausar("(Pressione ENTER para continuar...)")

            # Inicia o combate com a flag de tutorial ativada (não pode fugir)
            resultado = iniciar_combate(heroi, esqueleto, batalha_tutorial=True)

            if resultado == "vitoria":
                ui.limpar()
                ui.narrar(
                    "Você respira ofegante. O perigo imediato passou, mas a dor dos ferimentos é real."
                )
                time.sleep(1)
                ui.narrar(
                    "\nVasculhando os restos da criatura, você nota algo brilhando no meio dos ossos."
                )
                ui.narrar(
                    "É uma pequena garrafinha de vidro contendo um líquido avermelhado. O rótulo desgastado diz: 'Poção de Cura'."
                )
                ui.narrar(
                    "Você também encontra uma pequena bolsa de couro surrada presa à cintura do que sobrou da criatura."
                )
                ui.narrar("Dentro dela, algumas peças de cobre tilintam.")

                heroi.adicionar_item("pocao_cura")
                heroi.adicionar_dinheiro(15)

                ui.mostrar("\nVocê adquiriu [1 Poção de Cura] e [15 Peças de Cobre]!")

                mensagens_xp = heroi.ganhar_xp(esqueleto.xp_recompensa)
                for msg in mensagens_xp:
                    ui.mostrar(f"{msg}")

                ui.pausar("(Pressione ENTER para continuar a exploração...)")

                explorar(heroi)

            elif resultado == "derrota":
                tela_game_over()

        elif estado_atual == "carregar_jogo":
            ui.limpar()
            ui.mostrar("Procurando arquivos de save...")
            try:
                heroi_salvo, sala_salva = carregar_jogo()
            except SaveCorrompidoError:
                ui.mostrar("\nO arquivo de save está corrompido e não pôde ser carregado.")
                ui.mostrar("Comece um novo jogo e salve novamente para substituí-lo.")
                ui.pausar("(Pressione ENTER para voltar ao menu)")
                continue

            if heroi_salvo:
                ui.mostrar(f"\nSave encontrado! {ui.g(heroi_salvo, 'Bem-vindo', 'Bem-vinda')} de volta, {heroi_salvo.nome}.")
                ui.mostrar(
                    f"Status: Nível {heroi_salvo.level} | HP: {heroi_salvo.vida}/{heroi_salvo.vida_maxima}"
                )
                ui.pausar("(Pressione ENTER para continuar sua jornada...)")

                explorar(heroi_salvo, sala_inicial=sala_salva)
            else:
                ui.mostrar("\nNenhum jogo salvo foi encontrado.")
                ui.pausar("(Pressione ENTER para voltar ao menu)")

        elif estado_atual == "sair":
            ui.limpar()
            ui.mostrar("Obrigado por jogar. Até a próxima!")
            rodando = False


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    iniciar_jogo()
