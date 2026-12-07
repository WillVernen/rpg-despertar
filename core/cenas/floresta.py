import time
import random

from core import ui
from core.loja import colecionador_presente, mercador_floresta
from core.narrativa import iniciar_capitulo
from core.dados.inimigos import criar_inimigo
from core.combate import iniciar_combate
from core.cenas.comum import menu_personagem_livre


def cena_superficie(heroi):
    ui.limpar()
    ui.mostrar("\n" + "=" * 45)
    ui.mostrar("                 A SUPERFÍCIE                  ")
    ui.mostrar("=" * 45)
    ui.narrar("O ar frio da noite atinge o seu rosto. Você respira fundo.")
    ui.narrar("O cheiro de lodo e masmorra fica para trás. Você vê uma densa floresta de pinheiros sob o luar.")
    time.sleep(1)

    ui.narrar("\nVocê olha para cima e, cortando o céu escuro ao longe, uma luz circular gira lentamente.")
    ui.narrar("O Farol.")
    time.sleep(3)

    ui.narrar(f"\nParabéns, {heroi.nome}! Você sobreviveu à masmorra inicial.")
    ui.narrar("Mas a verdadeira jornada por respostas acabou de começar...")
    ui.mostrar("\n" + "=" * 45)
    ui.pausar()
    iniciar_capitulo(heroi, 1, "A Floresta Obscura")

    return "floresta_inicio"


def cena_acampamento(heroi):
    while True:
        ui.limpar()
        ui.mostrar("\n" + "=" * 45)
        ui.mostrar("              FOGO DE ACAMPAMENTO              ")
        ui.mostrar("=" * 45)
        ui.mostrar(f" {heroi.nome}: {heroi.vida}/{heroi.vida_maxima} HP")
        ui.mostrar("=" * 45)
        ui.mostrar("As chamas estalam suavemente, oferecendo um breve alívio contra o frio.")
        ui.mostrar("A luz afasta as sombras da floresta. Este é um local seguro.")
        ui.mostrar("=" * 45)

        ui.mostrar("1. Descansar junto ao fogo (Recupera todo o HP/MP)")
        ui.mostrar("2. Menu do Personagem (Salvar Jogo)")
        ui.mostrar("3. Retornar à trilha principal")
        ui.mostrar("=" * 45)

        escolha = ui.ler("\nO que você faz?: ")

        if escolha == "1":
            ui.limpar()
            if heroi.vida == heroi.vida_maxima and heroi.mana == heroi.mana_maxima:
                ui.narrar(f"Você já está totalmente {ui.g(heroi, 'descansado', 'descansada')}. Suas feridas estão curadas.")
            else:
                ui.narrar("Você se deita perto das chamas, fecha os olhos e dorme um sono sem sonhos...")
                time.sleep(3)
                heroi.vida = heroi.vida_maxima
                heroi.mana = heroi.mana_maxima
                ui.narrar(f"\nVocê acordou {ui.g(heroi, 'revigorado', 'revigorada')}! Seu HP e MP foram totalmente restaurados.")
            ui.pausar("(Pressione ENTER para continuar)")

        elif escolha == "2":
            menu_personagem_livre(heroi, "acampamento")

        elif escolha == "3":
            ui.limpar()
            ui.narrar("Você apaga as brasas com um pouco de terra e volta para a escuridão da floresta.")
            time.sleep(3)
            return "floresta_inicio"

        else:
            ui.mostrar("\nOpção inválida.")
            time.sleep(2)


def cena_floresta_inicio(heroi):
    while True:
        ui.limpar()
        ui.mostrar("\n" + "=" * 45)
        ui.mostrar("               A FLORESTA OBSCURA              ")
        ui.mostrar("=" * 45)
        ui.mostrar("O vento assobia entre os pinheiros altos. O Farol ilumina o céu distante.")
        ui.mostrar("A trilha se divide. De um lado, você vê a fumaça de um acampamento.")
        mercador = colecionador_presente(heroi)
        if mercador:
            ui.mostrar("Do outro, a figura encurvada de um mercador te observa.")
        else:
            ui.mostrar("Do outro, onde estava o mercador, só restam um pano vazio e uma pena de corvo.")
        ui.mostrar("=" * 45)

        ui.mostrar("1. Aproximar-se do Mercador Errante" if mercador else "1. Examinar o pano abandonado")
        ui.mostrar("2. Ir para o Fogo de Acampamento (Descansar e Salvar)")
        ui.mostrar("3. Seguir a trilha em direção ao Farol (Avançar na história)")
        ui.mostrar("4. Menu do Personagem")
        ui.mostrar("=" * 45)

        escolha = ui.ler("\nO que você faz?: ")

        if escolha == "1" and mercador:
            mercador_floresta(heroi)

        elif escolha == "1":
            ui.limpar()
            ui.narrar("Nenhuma mercadoria, nenhuma pegada. Só a pena negra, presa na trama do pano.")
            ui.narrar("O Colecionador se foi.")
            ui.pausar("(Pressione ENTER para voltar)")

        elif escolha == "2":
            ui.limpar()
            ui.narrar("Você caminha em direção à fumaça e encontra uma pequena clareira...")
            time.sleep(1)
            return "acampamento"  # Envia o jogador para a nova cena

        elif escolha == "3":
            ui.limpar()
            ui.narrar("Você se afasta do acampamento e entra na escuridão da trilha principal...")
            time.sleep(1)
            return "trilha_lobos"

        elif escolha == "4":
            menu_personagem_livre(heroi, "floresta_inicio")

        else:
            ui.mostrar("\nOpção inválida.")
            time.sleep(1)


def cena_trilha_lobos(heroi):
    # Inicializa o progresso para saber se o obstáculo já foi superado
    if "lobo_derrotado" not in heroi.progresso:
        heroi.progresso["lobo_derrotado"] = False

    narrado = None  # estado do lobo cuja descrição já foi digitada
    while True:
        ui.limpar()
        ui.mostrar("\n" + "=" * 45)
        ui.mostrar("          TRILHA PARA O FAROL - A PATRULHA         ")
        ui.mostrar("=" * 45)

        estado = heroi.progresso["lobo_derrotado"]
        narrar = ui.mostrar if narrado == estado else ui.narrar
        narrado = estado

        # Se o lobo já foi derrotado (ou despistado)
        if estado:
            narrar("O caminho de terra escura está silencioso.")
            narrar("A silhueta do Farol parece um pouco mais próxima agora.")
            ui.mostrar("=" * 45)
            ui.mostrar("1. Continuar a jornada em direção ao Farol")
            ui.mostrar("2. Voltar para o Acampamento")
            ui.mostrar("3. Menu do Personagem")
            ui.mostrar("=" * 45)

            escolha = ui.ler("\nO que você faz?: ")

            if escolha == "1":
                ui.limpar()
                ui.narrar("Você segue pela trilha, adentrando ainda mais os mistérios da floresta...")
                time.sleep(1)
                return "cabana"
            elif escolha == "2":
                return "floresta_inicio"
            elif escolha == "3":
                menu_personagem_livre(heroi, "trilha_lobos")
            else:
                ui.mostrar("\nOpção inválida.")
                time.sleep(1)

        # Se for a primeira vez encontrando o lobo
        else:
            narrar("Você avança sorrateiramente pela trilha. Um rosnado gutural corta o silêncio.")
            narrar("À frente, dois olhos vermelhos brilham na escuridão.")
            narrar("É um [Lobo Corrompido] patrulhando a área. Ele ainda não notou sua presença.")
            ui.mostrar("=" * 45)
            ui.mostrar("1. Tentar passar furtivamente pelas sombras (50% de chance de sucesso)")
            ui.mostrar("2. Armar uma emboscada e atacar primeiro (Garante um ataque extra)")
            ui.mostrar("3. Recuar furtivamente para o Acampamento")
            ui.mostrar("4. Menu do Personagem")
            ui.mostrar("=" * 45)

            escolha = ui.ler("\nO que você faz?: ")

            if escolha == "1":
                ui.limpar()
                ui.narrar("Você prende a respiração e pisa suavemente entre as folhas secas...")
                time.sleep(2)

                # RNG: Sorteia um número de 1 a 100. Se for <= 50, é sucesso.
                chance = random.randint(1, 100)

                if chance <= 50:
                    ui.narrar("\nSUCESSO! Você desliza pelas sombras como um fantasma.")
                    ui.narrar("A fera não percebe nada, e você deixa o perigo para trás.")
                    heroi.progresso["lobo_derrotado"] = True
                    ui.pausar("(Pressione ENTER para continuar)")
                else:
                    ui.narrar("\n*CRACK*... Você pisa em um galho seco!")
                    ui.narrar("O Lobo Corrompido se vira e avança violentamente na sua direção!")
                    ui.pausar("(Pressione ENTER para se defender!)")

                    lobo = criar_inimigo("lobo_corrompido")
                    resultado = iniciar_combate(
                        heroi, lobo
                    )  # Combate normal, você perdeu a surpresa

                    if resultado == "vitoria":
                        resolver_vitoria_lobo(heroi, lobo)
                    elif resultado == "fuga":
                        ui.limpar()
                        ui.narrar("Você corre de volta para a segurança do Acampamento com o coração acelerado.")
                        time.sleep(2)
                        return "floresta_inicio"  # Retorna o jogador para a área segura
                    else:
                        return "derrota"

            elif escolha == "2":
                ui.limpar()
                ui.narrar("Você saca sua arma e aguarda o momento perfeito no matagal...")
                ui.pausar("(Pressione ENTER para saltar sobre a fera!)")

                lobo = criar_inimigo("lobo_corrompido")
                # Chama o combate passando emboscada=True
                resultado = iniciar_combate(heroi, lobo, emboscada=True)

                if resultado == "vitoria":
                    resolver_vitoria_lobo(heroi, lobo)
                elif resultado == "fuga":
                    ui.limpar()
                    ui.narrar("Você abandona a luta e recua correndo para a beirada da floresta.")
                    time.sleep(2)
                    return "floresta_inicio"  # Retorna o jogador para a área segura
                else:
                    return "derrota"

            elif escolha == "3":
                return "floresta_inicio"

            elif escolha == "4":
                menu_personagem_livre(heroi, "trilha_lobos")
            else:
                ui.mostrar("\nOpção inválida.")
                time.sleep(1)


def cena_bosque(heroi):
    """Provisória: o Bosque dos Sussurros (§1.4) ainda não foi implementado."""
    while True:
        ui.limpar()
        ui.cabecalho("O BOSQUE DOS SUSSURROS")
        ui.mostrar("[Fim do conteúdo atual: o Bosque chega na próxima atualização.]")
        escolha = ui.escolher(
            None,
            {
                "1": "Voltar ao início da floresta",
                "2": "Menu do Personagem",
                "3": "Encerrar a jornada por aqui",
            },
        )
        if escolha == "1":
            return "floresta_inicio"
        if escolha == "3":
            return "fim_de_jogo"
        menu_personagem_livre(heroi, "bosque")


def resolver_vitoria_lobo(heroi, inimigo_derrotado):
    """Função auxiliar para entregar o loot se o jogador vencer o lobo."""
    ui.limpar()
    ui.narrar("A fera demoníaca cai inerte no chão, dissipando uma fumaça negra.")
    time.sleep(1)
    ui.narrar("\nVasculhando os restos mortais, você encontra [1 Dente de Lobo] e [10 Peças de Cobre].")

    heroi.adicionar_item("dente_lobo")
    heroi.adicionar_dinheiro(10)
    heroi.progresso["lobo_derrotado"] = True

    # Entrega o XP do lobo
    mensagens_xp = heroi.ganhar_xp(inimigo_derrotado.xp_recompensa)
    for msg in mensagens_xp:
        ui.mostrar(f"{msg}")

    ui.pausar("(Pressione ENTER para continuar a exploração...)")
