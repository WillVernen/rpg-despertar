import sys
import time
from core import ui
from core.menu import escolher_slot, menu_principal, tela_creditos, tela_game_over
from core.historia import introducao
from core.entidades import Jogador
from core.dados.inimigos import criar_inimigo
from core.combate import iniciar_combate
from core.cenas import iniciar_exploracao
from core.opcoes import carregar_opcoes
from core.save import carregar_jogo, usar_slot, SaveCorrompidoError


def explorar(heroi, sala_inicial="bifurcacao"):
    """Roda a exploração; mostra o Game Over se o herói morrer e os créditos no fim da jornada."""
    resultado = iniciar_exploracao(heroi, sala_inicial=sala_inicial)
    if resultado == "derrota":
        tela_game_over()
    elif resultado == "fim_de_jogo":
        tela_creditos()


def iniciar_jogo():
    rodando = True

    while rodando:
        estado_atual = menu_principal()

        if estado_atual == "novo_jogo":
            slot = escolher_slot("NOVA JORNADA: ESCOLHA UM ESPAÇO", novo_jogo=True)
            if slot is None:
                continue
            usar_slot(slot)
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
                ui.narrar("Dentro dela, algumas moedas tilintam.")

                heroi.adicionar_item("pocao_cura")
                heroi.adicionar_dinheiro(15)

                ui.mostrar("\nVocê adquiriu [1 Poção de Cura] e [15 Peças de Ouro]!")

                mensagens_xp = heroi.ganhar_xp(esqueleto.xp_recompensa)
                for msg in mensagens_xp:
                    ui.mostrar(f"{msg}")

                ui.pausar("(Pressione ENTER para continuar a exploração...)")

                explorar(heroi)

            elif resultado == "derrota":
                tela_game_over()

        elif estado_atual == "carregar_jogo":
            slot = escolher_slot("CARREGAR JOGO")
            if slot is None:
                continue
            ui.limpar()
            try:
                heroi_salvo, sala_salva = carregar_jogo(slot)
            except SaveCorrompidoError:
                ui.mostrar("\nO arquivo de save está corrompido e não pôde ser carregado.")
                ui.mostrar("Comece um novo jogo e salve novamente para substituí-lo.")
                ui.pausar("(Pressione ENTER para voltar ao menu)")
                continue

            if heroi_salvo:
                usar_slot(slot)
                ui.mostrar(f"\nSave encontrado! {ui.g(heroi_salvo, 'Bem-vindo', 'Bem-vinda')} de volta, {heroi_salvo.nome}.")
                ui.mostrar(
                    f"Status: Nível {heroi_salvo.level} | HP: {heroi_salvo.vida}/{heroi_salvo.vida_maxima}"
                )
                ui.pausar("(Pressione ENTER para continuar sua jornada...)")

                explorar(heroi_salvo, sala_inicial=sala_salva)
            else:
                ui.mostrar("\nEste espaço está vazio.")
                ui.pausar("(Pressione ENTER para voltar ao menu)")

        elif estado_atual == "sair":
            ui.limpar()
            ui.mostrar("Obrigado por jogar. Até a próxima!")
            rodando = False


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ui.preparar_terminal()
    carregar_opcoes()
    try:
        iniciar_jogo()
    except KeyboardInterrupt:
        pass
    except Exception:
        # No .exe a janela fecharia na hora: mostra o erro para o jogador poder relatá-lo.
        if not getattr(sys, "frozen", False):
            raise
        import traceback

        traceback.print_exc()
        input("\nOcorreu um erro inesperado. Anote a mensagem acima e pressione ENTER para sair.")
