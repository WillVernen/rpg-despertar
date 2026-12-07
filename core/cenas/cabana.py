"""
A Cabana de Bastião (ROTEIRO §1.3).

Flags em `progresso`: `anel_revelado`, `nome_nina`, `sombras_alertadas`,
`bastiao` ("misericordia" | "pocao" | "abandonado") e `cabana_concluida`.
"""

from core import ui
from core.cenas.comum import menu_personagem_livre
from core.dados import itens
from core.loja import ANEL, FICHA
from core.narrativa import dialogo_limitado, obter_fragmento

XP_CABANA = 130
PERGUNTAS_POSSIVEIS = 2


def cena_cabana(heroi):
    if heroi.progresso.get("cabana_concluida"):
        ui.limpar()
        ui.narrar("A cabana ficou para trás, silenciosa na névoa. Não há mais nada para você ali.")
        ui.pausar()
        return "bosque"

    ui.limpar()
    ui.cabecalho("A CABANA NA NÉVOA")
    ui.narrar("A névoa engrossa. Entre os pinheiros surge uma cabana semidestruída.")
    ui.narrar("Há uma luz fraca lá dentro, e o som de alguém respirando com dificuldade.")

    while True:
        escolha = ui.escolher(
            None,
            {"1": "Entrar na cabana", "2": "Menu do Personagem", "3": "Voltar à trilha"},
        )
        if escolha == "1":
            break
        if escolha == "2":
            menu_personagem_livre(heroi, "cabana")
            ui.limpar()
        else:
            return "trilha_lobos"

    _abertura(heroi)
    _perguntas(heroi)
    _entregar_chave(heroi)
    _destino(heroi)
    _concluir(heroi)
    return "bosque"


def _abertura(heroi):
    ui.limpar()
    ui.narrar("Um homem com os restos de uma farda de guarda está caído contra a parede.")
    ui.narrar("Há um ferimento aberto no flanco, e as veias em volta dele estão escurecendo.")
    fugitivo = ui.g(heroi, "o fugitivo. O #402", "a fugitiva. A #402")
    ui.narrar(f"\nBastião: \"Você... {fugitivo}. Elara conseguiu, então.\"")

    if heroi.possui(ANEL):
        _revelar_anel(heroi)
    if heroi.progresso.get("anel_vendido"):
        _alerta_da_ficha(heroi)
    ui.pausar()


def _revelar_anel(heroi):
    heroi.progresso["anel_revelado"] = True
    ui.narrar("\nOs olhos dele param no seu anel. O corvo gravado aquece, como se acordasse.")
    if heroi.equipado("acessorio") == ANEL:
        ui.mostrar(f"[{itens.descricao(ANEL, heroi.progresso)}]")
    else:
        ui.mostrar("[O anel despertou. Equipe-o como acessório para sentir o efeito.]")


def _alerta_da_ficha(heroi):
    heroi.progresso["sombras_alertadas"] = True
    if not heroi.tem_item(FICHA):
        return
    ui.narrar("\nEle vê a ficha de cobre entre as suas coisas e tenta se arrastar para longe.")
    ui.narrar("Bastião: \"Jogue isso fora! É a marca do Colecionador...\"")
    ui.narrar("Bastião: \"Ele vende para as Sombras. Agora eles sabem onde você está.\"")
    escolha = ui.escolher(None, {"1": "Jogar a ficha fora", "2": "Ficar com a ficha"})
    if escolha == "1":
        heroi.remover_item(FICHA)
        ui.narrar("\nA ficha some no escuro. Bastião fecha os olhos.")
        ui.narrar("Bastião: \"É tarde demais... mas fez bem.\"")
    else:
        ui.narrar("\nVocê guarda a ficha. Bastião balança a cabeça, sem forças para insistir.")


def _perguntas(heroi):
    arconte_citado = False

    def sobre_o_santuario(*linhas):
        def resposta(_heroi):
            nonlocal arconte_citado
            if arconte_citado:
                return list(linhas)
            arconte_citado = True
            return [*linhas, '"O Arconte nunca deixa ninguém ir embora."']

        return resposta

    def me_conhece(h):
        if h.progresso.get("anel_vendido"):
            return '"Ele tinha um anel igual ao seu dedo... era seu?"'
        if h.possui(ANEL):
            return [
                '"Esse sinete... é dos Vigilantes do Farol."',
                '"Ninguém usa um desses por engano. Você era da cúpula."',
            ]
        return '"Seu rosto... não. Impossível."'

    ui.limpar()
    ui.narrar("A infecção avança a cada palavra. Não vai dar para perguntar tudo.")
    dialogo_limitado(
        heroi,
        "PERGUNTAR A BASTIÃO",
        [
            {
                "id": "lugar",
                "texto": "Que lugar era aquele?",
                "resposta": sobre_o_santuario(
                    '"O Santuário Cinzento. Prisão e laboratório."',
                    '"Lá eles tiram de você o que dói. E depois tiram o resto."',
                ),
            },
            {
                "id": "elara",
                "texto": "Quem é Elara?",
                "resposta": sobre_o_santuario(
                    '"Pesquisadora-chefe. Sabotou a instalação para te soltar antes da limpeza terminar."',
                    '"Não sei o que ela ganha com isso."',
                ),
            },
            {"id": "conhece", "texto": "Você me conhece?", "resposta": me_conhece},
            {
                "id": "familia",
                "texto": "Você tem família?",
                "resposta": [
                    '"Uma filha. Nina. Ela tinha os olhos da mãe..."',
                    "(É a única vez que ele sorri.)",
                ],
                "flag": "nome_nina",
            },
        ],
        PERGUNTAS_POSSIVEIS,
        interlocutor="Bastião",
        ao_perguntar=_avancar_infeccao,
    )


def _avancar_infeccao(_heroi, restantes):
    if restantes:
        ui.narrar("\nAs veias escuras sobem pelo pescoço dele. A voz fica mais rouca.")
    else:
        ui.narrar("\nUm tremor sacode o corpo inteiro. Por um instante, os olhos dele ficam negros.")


def _entregar_chave(heroi):
    ui.limpar()
    ui.narrar("Com a mão trêmula, Bastião arranca uma chave pesada do cinto.")
    ui.narrar("Bastião: \"O portão da ponte. Sem ela você não chega ao Farol.\"")
    heroi.adicionar_item("chave_ferro")
    ui.mostrar(f"\nVocê recebeu: {itens.nome('chave_ferro')}.")
    ui.narrar("\nBastião: \"Eu não tenho muito tempo. Daqui a pouco não vou ser eu.\"")


def _destino(heroi):
    destinos = [("misericordia", "Dar a ele um fim misericordioso, enquanto ainda é humano")]
    if heroi.tem_item("pocao_cura"):
        destinos.append(("pocao", "Gastar 1 Poção de Cura para retardar a transformação"))
    destinos.append(("abandonado", "Pegar a chave e partir"))

    opcoes = {str(i): rotulo for i, (_, rotulo) in enumerate(destinos, start=1)}
    escolha = ui.escolher("O DESTINO DE BASTIÃO", opcoes)
    destino = destinos[int(escolha) - 1][0]
    heroi.progresso["bastiao"] = destino
    ui.limpar()

    if destino == "misericordia":
        ui.narrar("Ele entende antes de você dizer qualquer coisa, e agradece com um aceno.")
        ui.narrar("Bastião: \"Leve isto. E o mapa: há um atalho pelo bosque.\"")
        ui.narrar("Você faz o que precisa ser feito. Bastião morre humano.")
        heroi.adicionar_item("amuleto_vigia")
        heroi.adicionar_item("mapa_bosque")
        ui.mostrar(
            f"\nVocê recebeu: {itens.nome('amuleto_vigia')} "
            f"({itens.descricao('amuleto_vigia')}) e {itens.nome('mapa_bosque')}."
        )
        obter_fragmento(heroi, "bastiao")
    elif destino == "pocao":
        heroi.remover_item("pocao_cura")
        ui.narrar("Você derrama a poção entre os lábios dele. As veias recuam um pouco.")
        ui.narrar("Bastião: \"Isso me dá algumas horas. Tome, queima o que vem das Sombras.\"")
        ui.narrar("Ele se levanta, apoiado na parede, e pega a lança.")
        ui.narrar("Bastião: \"Vá. Eu seguro o que vier atrás de você.\"")
        heroi.adicionar_item("oleo_solar")
        ui.mostrar(f"\nVocê recebeu: {itens.nome('oleo_solar')}.")
    else:
        ui.narrar("Você guarda a chave e sai sem olhar para trás.")
        ui.narrar("Já entre as árvores, um uivo desumano vem da cabana.")
    ui.pausar()


def _concluir(heroi):
    heroi.progresso["cabana_concluida"] = True
    ui.limpar()
    ui.narrar("Você deixa a cabana e segue para o Bosque.")
    for msg in heroi.ganhar_xp(XP_CABANA):
        ui.mostrar(msg)
    ui.pausar()
