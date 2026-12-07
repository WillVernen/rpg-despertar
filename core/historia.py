from core import ui
import time


GENEROS = {"1": ("masculino", "Um homem"), "2": ("feminino", "Uma mulher")}


def escolher_genero():
    ui.narrar("\nUma poça d'água se formou entre as pedras. Você se inclina sobre ela.")
    ui.narrar("A superfície se aquieta e um rosto te encara de volta. Quem você vê?")
    opcoes = {chave: rotulo for chave, (_, rotulo) in GENEROS.items()}
    chave = ui.escolher(None, opcoes, prompt="No reflexo está: ")
    return GENEROS[chave][0]


def pedir_nome(pergunta):
    nome = ""
    while not nome:
        nome = ui.ler(pergunta).strip()
    return nome


def introducao(pular=False):
    """Roda a abertura e devolve (nome, genero)."""
    if pular:
        genero = escolher_genero()
        nome_jogador = pedir_nome("Qual é o seu nome? \n> ")
        ui.narrar("\nDas sombras, uma figura decrépita avança para atacar!")
        ui.pausar("(Pressione ENTER para entrar em combate...)")
        return nome_jogador, genero

    ui.narrar(
        "Sua cabeça lateja. O frio do chão de pedra é a primeira coisa que você sente."
    )
    time.sleep(1)
    ui.narrar(
        "Você abre os olhos lentamente. A escuridão é quase total, quebrada apenas por frestas de luz."
    )
    ui.narrar(
        "Você não lembra como chegou aqui. Na verdade... você não lembra de absolutamente nada."
    )
    time.sleep(1)

    genero = escolher_genero()

    ui.narrar(
        "\nTateando os próprios bolsos da calça em busca de respostas, seus dedos encontram um pedaço de papel amassado."
    )
    ui.narrar(
        "Forçando a vista, você percebe para o seu alívio que ainda sabe ler. O bilhete diz:"
    )
    ui.mostrar("-" * 50)
    time.sleep(1)

    nome_jogador = pedir_nome("No topo do bilhete está escrito o seu nome. Qual é? \n> ")

    ui.mostrar("-" * 50)
    ui.narrar(
        f"'{nome_jogador}, se você está lendo isso, o pior já aconteceu.'", 0.05
    )
    ui.narrar(
        "'Eles sabem que você acordou. Não confie nas sombras e não pare de se mover.'",
        0.05,
    )
    ui.narrar("'Encontre o farol.'", 0.08)
    ui.narrar("Ass.: Elara.", 0.05)
    ui.mostrar("-" * 50)

    time.sleep(1)
    ui.narrar(
        f"\n'{nome_jogador}... Esse é o meu nome. Mas quem é Elara? O que aconteceu comigo?'"
    )
    time.sleep(1)
    ui.narrar(
        "\nDe repente, o som de passos pesados e rasgados ecoa pela escuridão, vindo na sua direção."
    )
    ui.narrar(
        "Você olha ao redor desesperado, encontra uma pequena viga de madeira no chão e a pega sem hesitar."
    )
    ui.narrar("Das sombras, uma figura decrépita avança para atacar!")

    ui.pausar("(Pressione ENTER para entrar em combate...)")

    return nome_jogador, genero
