import time

from core import ui
from core.dados import itens, moedas
from core.dados.inimigos import criar_inimigo
from core.combate import iniciar_combate
from core.narrativa import obter_fragmento
from core.cenas.comum import escolher_item_inventario, menu_personagem_livre


def cena_bifurcacao(heroi):
    # Inicializa a variável de progresso desta sala se ela ainda não existir
    if "estatua_vasculhada" not in heroi.progresso:
        heroi.progresso["estatua_vasculhada"] = False

    while True:
        ui.limpar()
        ui.mostrar("\n" + "=" * 45)
        ui.mostrar("             A BIFURCAÇÃO DE PEDRA             ")
        ui.mostrar("=" * 45)
        ui.mostrar(f" {heroi.nome}: {heroi.vida}/{heroi.vida_maxima} HP")
        ui.mostrar("=" * 45)
        ui.mostrar("Você está em um corredor úmido. O caminho se divide em dois.")
        ui.mostrar("1. Aproximar-se da porta de madeira (Luz fraca e calor emanando debaixo dela)")
        ui.mostrar("2. Descer a escadaria espiral (Vento gelado e escuridão profunda)")

        # A opção 3 só aparece se a estátua ainda não foi vasculhada
        if not heroi.progresso["estatua_vasculhada"]:
            ui.mostrar("3. Investigar a estátua peculiar no centro da bifurcação")

        ui.mostrar("4. Menu do Personagem (Status e Inventário)")
        ui.mostrar("=" * 45)

        escolha = ui.ler("\nO que você faz?: ")

        if escolha == "1":
            ui.limpar()
            ui.narrar("Você empurra a pesada porta de madeira. Suas dobradiças rangem ecoando pelo corredor...")
            time.sleep(1)
            return "porta_madeira"  # Retorna o nome da próxima sala

        elif escolha == "2":
            ui.limpar()
            ui.narrar("Você engole em seco e começa a descer os degraus escorregadios. O frio penetra seus ossos...")
            time.sleep(1)
            return "escadaria"  # Retorna o nome da próxima sala

        elif escolha == "3" and not heroi.progresso["estatua_vasculhada"]:
            ui.limpar()
            ui.narrar("Você se aproxima da estátua. É a figura de um corvo de pedra segurando um farol em miniatura.")
            time.sleep(1)
            ui.narrar("O Farol... A mesma palavra do bilhete de Elara. Quem construiu isso?")
            ui.narrar("Ao tocar na miniatura do farol, você ouve um leve 'click'. Um compartimento oculto se abre na base.")
            ui.narrar("Lá dentro, você encontra um Anel com Emblema Apagado e 5 Peças de Prata (PP)!")
            ui.narrar("O emblema é um corvo gasto, quase ilegível.")

            # Adiciona os itens e atualiza o progresso para a opção sumir do menu
            heroi.adicionar_item("anel_emblema_apagado")
            heroi.adicionar_dinheiro(5 * moedas.PP)
            heroi.progresso["estatua_vasculhada"] = True
            heroi.progresso["anel_obtido"] = True

            if not obter_fragmento(heroi, "anel_estatua"):
                ui.pausar("(Pressione ENTER para voltar)")

        elif escolha == "4":
            menu_personagem_livre(heroi, "bifurcacao")

        else:
            ui.mostrar("\nOpção inválida. Tente novamente.")
            time.sleep(1)


def cena_porta_madeira(heroi):
    # Setup inicial do progresso desta sala
    if "espada_encontrada" not in heroi.progresso:
        heroi.progresso["espada_encontrada"] = False
    if "diario_lido" not in heroi.progresso:
        heroi.progresso["diario_lido"] = False

    while True:
        ui.limpar()
        ui.mostrar("\n" + "=" * 45)
        ui.mostrar("              ALOJAMENTO DOS GUARDAS           ")
        ui.mostrar("=" * 45)
        ui.mostrar("Uma pequena sala iluminada por uma tocha moribunda.")
        ui.mostrar("Há uma mesa bagunçada e um suporte de armas enferrujado.")
        ui.mostrar("É um beco sem saída. A única saída é por onde você entrou.")
        ui.mostrar("=" * 45)

        if not heroi.progresso["espada_encontrada"]:
            ui.mostrar("1. Vasculhar o suporte de armas")
        else:
            ui.mostrar("1. (Suporte de armas vazio)")

        ui.mostrar("2. Ler o livro aberto sobre a mesa")
        ui.mostrar("3. Voltar para a Bifurcação")
        ui.mostrar("4. Menu do Personagem")
        ui.mostrar("=" * 45)

        escolha = ui.ler("\nO que você faz?: ")

        if escolha == "1" and not heroi.progresso["espada_encontrada"]:
            ui.limpar()
            ui.narrar("A maioria das armas está quebrada ou inútil.")
            ui.narrar("Porém, você encontra uma Espada Curta de Ferro em condições aceitáveis.")
            ui.narrar("É muito melhor que sua viga de madeira.")

            heroi.equipar("espada_curta_ferro")
            heroi.progresso["espada_encontrada"] = True

            ui.mostrar(f"\nVocê equipou a Espada Curta de Ferro. Seu ataque subiu para {heroi.calcular_ataque()}!")
            ui.pausar("(Pressione ENTER para voltar)")

        elif escolha == "2":
            ui.limpar()
            ui.narrar("As páginas estão manchadas de sangue seco. Uma entrada recente chama atenção:")
            ui.mostrar("\n" + "-" * 40)
            ui.narrar("'A cobaia #402 acordou mais cedo que o previsto.'", 0.04)
            perigo = ui.g(heroi, "o tornam perigoso", "a tornam perigosa")
            ui.narrar(f"'O soro do esquecimento funcionou, mas as memórias residuais {perigo}.'", 0.04)
            ui.narrar(f"'Se {ui.g(heroi, 'ele', 'ela')} tentar chegar ao Farol, ativem as Sombras.'", 0.04)
            ui.mostrar("-" * 40)

            if not heroi.progresso["diario_lido"]:
                ui.narrar("\nSua mente dispara. Cobaia #402? Soro do esquecimento? Isso explica sua perda de memória.")
                heroi.progresso["diario_lido"] = True

            if not obter_fragmento(heroi, "diario_guardas"):
                ui.pausar("(Pressione ENTER para voltar)")

        elif escolha == "3":
            ui.limpar()
            ui.narrar("Você deixa o alojamento e volta para o corredor frio.")
            time.sleep(1)
            return "bifurcacao"  # Retorna para a sala anterior!

        elif escolha == "4":
            menu_personagem_livre(heroi, "porta_madeira")

        else:
            ui.mostrar("\nOpção inválida ou já realizada.")
            time.sleep(1)


def cena_escadaria(heroi):
    ui.limpar()
    ui.narrar("Você desce os degraus em espiral com cuidado.")
    ui.narrar("A luz da tocha vai ficando para trás até você ser engolido pela escuridão.")
    time.sleep(1)

    ui.narrar("\nDe repente, um degrau quebrado cede sob o seu peso!")

    ui.mostrar("\n1. Tentar pular para o próximo degrau (Requer sorte/agilidade)")
    ui.mostrar("2. Segurar-se nas pedras da parede")

    escolha = ui.ler("\nReação rápida! (1-2): ")

    ui.limpar()
    if escolha == "1":
        ui.narrar("Você salta no escuro! Seu pé escorrega ao aterrissar e você torce o tornozelo.")
        dano = heroi.receber_dano(5, ignorar_defesa=True)
        ui.mostrar(f"\nVocê sofreu {dano} de dano pela queda. HP atual: {heroi.vida}/{heroi.vida_maxima}")
    else:
        ui.narrar("Você rasga as mãos nas pedras afiadas, mas consegue se estabilizar sem cair.")
        ui.narrar(f"Apesar do susto, você está {ui.g(heroi, 'ileso', 'ilesa')}.")

    ui.pausar("(Pressione ENTER para continuar descendo...)")

    ui.limpar()
    ui.narrar("Após alguns minutos de descida tensa, a escadaria termina.")
    ui.narrar("O som de água corrente ecoa pelas paredes.")
    time.sleep(3)

    return "salao_alagado"  # Encaminha para o próximo grande nível do jogo


def cena_salao_alagado(heroi):
    # Setup de progresso para garantir que o monstro só apareça uma vez
    if "guardiao_morto" not in heroi.progresso:
        heroi.progresso["guardiao_morto"] = False

    ui.limpar()
    ui.mostrar("\n" + "=" * 45)
    ui.mostrar("                 O SALÃO ALAGADO               ")
    ui.mostrar("=" * 45)
    ui.narrar("Você pisa em uma poça d'água gélida até a altura dos tornozelos.")
    ui.narrar("O cheiro de lodo e decomposição é insuportável.")

    # Se o monstro ainda não foi morto, a batalha inicia!
    if not heroi.progresso["guardiao_morto"]:
        time.sleep(1)
        ui.narrar("\nDe repente, a água começa a borbulhar violentamente à sua frente.")
        ui.narrar("Uma abominação feita de ossos e lodo se ergue para bloquear a passagem!")
        ui.pausar("(Pressione ENTER para se defender!)")

        # Instancia um inimigo mais forte e chama a função de combate
        guardiao = criar_inimigo("aberracao_lodo")
        resultado = iniciar_combate(
            heroi, guardiao, batalha_tutorial=True
        )  # True para impedir fuga

        if resultado == "vitoria":
            ui.limpar()
            ui.narrar("A abominação solta um guincho estridente e se dissolve em uma poça de lama escura.")
            time.sleep(1)
            ui.narrar("\nNo meio dos restos da criatura, algo brilha com uma luz azul intensa.")
            ui.narrar("Você se abaixa e recolhe um [Olho de Safira] e [20 Peças de Cobre].")

            heroi.adicionar_item("olho_safira")
            heroi.adicionar_dinheiro(20)
            heroi.progresso["guardiao_morto"] = True

            mensagens_xp = heroi.ganhar_xp(guardiao.xp_recompensa)
            for msg in mensagens_xp:
                ui.mostrar(f"{msg}")

            ui.pausar("(Pressione ENTER para prosseguir para o fundo do salão...)")
        else:
            # Se o herói morrer, retorna 'derrota' para encerrar o motor
            return "derrota"

    # Se já matou o monstro (ou acabou de matar), avança para a porta
    return "enigma_porta"


def cena_enigma_porta(heroi):
    primeira_vez = True
    while True:
        ui.limpar()
        ui.mostrar("\n" + "=" * 45)
        ui.mostrar("             O PORTÃO DOS OBSERVADORES         ")
        ui.mostrar("=" * 45)
        narrar = ui.narrar if primeira_vez else ui.mostrar
        primeira_vez = False
        narrar("No final do salão, um gigantesco portão de bronze barra a saída.")
        narrar("No centro da porta, há o rosto esculpido de um gigante com a boca aberta.")
        narrar("A órbita esquerda do gigante abriga um rubi cravado, mas a órbita direita está VAZIA.")
        ui.mostrar("=" * 45)

        ui.mostrar("1. Ler a inscrição na base do portão")
        ui.mostrar("2. Tentar empurrar o portão com força bruta")
        ui.mostrar("3. Abrir Inventário e usar um item na órbita vazia")
        ui.mostrar("4. Menu do Personagem")

        escolha = ui.ler("\nO que você faz?: ")

        if escolha == "1":
            ui.limpar()
            ui.mostrar("\n" + "-" * 45)
            ui.narrar("'O Guardião das águas afogadas retém a visão.'", 0.04)
            ui.narrar("'Devolva ao sentinela o que o lodo escondeu,'", 0.04)
            ui.narrar("'e o caminho para as estrelas se abrirá.'", 0.04)
            ui.mostrar("-" * 45)
            ui.pausar("(Pressione ENTER para voltar)")

        elif escolha == "2":
            ui.limpar()
            ui.narrar("Você empurra com todas as suas forças, mas o bronze denso não cede um milímetro sequer.")
            ui.pausar("(Pressione ENTER para voltar)")

        elif escolha == "3":
            ui.limpar()
            item_id = escolher_item_inventario(
                heroi,
                "\nEscolha o número do item para inserir na órbita (ou '0' para voltar): ",
            )
            if item_id == "olho_safira":
                ui.limpar()
                ui.narrar("Você pega o Olho de Safira úmido e o encaixa perfeitamente na órbita vazia.")
                time.sleep(1)
                ui.narrar("\nUm som profundo de engrenagens ancestrais ecoa pelo salão!")
                ui.narrar("O rosto do gigante parece se iluminar, e as pesadas portas se abrem lentamente...")

                heroi.remover_item("olho_safira")

                ui.pausar("(Pressione ENTER para atravessar o portão!)")
                return "superficie"

            if item_id:
                ui.narrar(f"\nVocê tenta encaixar o(a) {itens.nome(item_id)} na órbita, mas a peça não entra. Nada acontece.")
            ui.pausar("(Pressione ENTER para voltar)")

        elif escolha == "4":
            menu_personagem_livre(heroi, "enigma_porta")

        else:
            ui.mostrar("\nOpção inválida.")
            time.sleep(1)
