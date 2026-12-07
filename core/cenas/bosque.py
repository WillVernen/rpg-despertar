"""
O Bosque dos Sussurros e a fogueira de Elara (ROTEIRO §1.4).

Flags em `progresso`: `espectro_derrotado`, `cacador_resolvido` (vencido ou
contornado com o Mapa), `bastiao_oco_derrotado` e `fogueira_alcancada`.
"""

from core import ui
from core.cenas.comum import menu_personagem_livre
from core.combate import iniciar_combate
from core.dados import itens
from core.dados.inimigos import criar_inimigo
from core.narrativa import obter_fragmento
from core.save import salvar_jogo

XP_FOGUEIRA = 75
COBRE_CACADOR = 30
POCOES_DO_BAU = 2

BILHETE = [
    '"O Farol não é um lugar seguro, mas é o único jeito de desligar o que eles começaram.',
    ' Se eu não estiver na ponte, siga a luz — mas não confie no que ela mostrar."',
]


def cena_bosque(heroi):
    ui.limpar()
    ui.cabecalho("O BOSQUE DOS SUSSURROS")
    if heroi.progresso.get("fogueira_alcancada"):
        ui.narrar("Você já conhece o caminho entre os troncos e volta à fogueira apagada.")
        ui.pausar()
        return "fogueira_elara"

    ui.narrar("A floresta se fecha. Os troncos são tão juntos que o feixe do Farol mal passa.")
    ui.narrar("Há vozes entre eles, mas nenhuma boca.")
    ui.narrar('  "...não conte ao papai..."')
    ui.narrar('  "...foi minha culpa..."')
    ui.narrar('  "...deixa a luz acesa, só hoje..."')
    ui.narrar("São memórias soltas, de gente que você nunca viu.")
    if heroi.progresso.get("bastiao") == "pocao":
        ui.narrar("\nLonge, atrás de você, uma lança bate em alguma coisa. Bastião ainda está de pé.")

    while etapa := _proxima_etapa(heroi):
        escolha = ui.escolher(
            None,
            {
                "1": "Avançar pelo bosque",
                "2": "Menu do Personagem",
                "3": "Voltar ao início da floresta",
            },
        )
        if escolha == "2":
            menu_personagem_livre(heroi, "bosque")
            ui.limpar()
            continue
        if escolha == "3":
            return "floresta_inicio"
        ui.limpar()
        destino = etapa(heroi)
        if destino:
            return destino
    return "fogueira_elara"


def _proxima_etapa(heroi):
    progresso = heroi.progresso
    if not progresso.get("espectro_derrotado"):
        return _espectro
    if not progresso.get("cacador_resolvido"):
        return _atalho if heroi.tem_item("mapa_bosque") else _cacador
    if progresso.get("bastiao") == "abandonado" and not progresso.get("bastiao_oco_derrotado"):
        return _bastiao_oco
    return None


def _combater(heroi, inimigo_id, flag):
    """Devolve (inimigo, None) na vitória ou (None, próxima sala) se a luta não foi vencida."""
    inimigo = criar_inimigo(inimigo_id)
    resultado = iniciar_combate(heroi, inimigo)
    if resultado == "fuga":
        ui.limpar()
        ui.narrar("Você corre até as árvores rarearem e as vozes ficarem para trás.")
        ui.pausar()
        return None, "floresta_inicio"
    if resultado != "vitoria":
        return None, "derrota"
    heroi.progresso[flag] = True
    ui.limpar()
    return inimigo, None


def _ganhar_xp(heroi, quantidade):
    for msg in heroi.ganhar_xp(quantidade):
        ui.mostrar(msg)


def _espectro(heroi):
    ui.narrar("As vozes param de uma vez. A névoa se junta no meio da trilha e toma forma.")
    ui.narrar("É uma memória que alguém jogou fora, e ela quer um lugar para ficar.")
    ui.pausar("(Pressione ENTER para lutar)")
    inimigo, destino = _combater(heroi, "espectro_nevoa", "espectro_derrotado")
    if destino:
        return destino
    ui.narrar("Não sobra nada no chão. Era só uma lembrança.")
    _ganhar_xp(heroi, inimigo.xp_recompensa)
    ui.pausar()
    return None


def _atalho(heroi):
    heroi.progresso["cacador_resolvido"] = True
    ui.narrar("Você abre o Mapa do Bosque. O traço de Bastião sai da trilha, por um leito seco.")
    ui.narrar("Ao longe, alguém afia uma faca. O som não se aproxima.")
    ui.narrar("\nSob uma raiz marcada no mapa há um baú pequeno, de farda e musgo.")
    pocoes = heroi.adicionar_item("pocao_mana", POCOES_DO_BAU)
    if pocoes:
        ui.mostrar(f"Você recebeu: {pocoes}x {itens.nome('pocao_mana')}.")
    else:
        ui.mostrar("Sua mochila não comporta mais nada do que há ali.")
    ui.pausar()
    return None


def _cacador(heroi):
    ui.narrar("Um estalo à esquerda, outro à direita. Alguém está dando a volta em você.")
    ui.narrar("Ele usa o que sobrou de uma farda do Santuário. Os olhos estão negros.")
    ui.pausar("(Pressione ENTER para se defender!)")
    inimigo, destino = _combater(heroi, "cacador_corrompido", "cacador_resolvido")
    if destino:
        return destino
    heroi.adicionar_dinheiro(COBRE_CACADOR)
    pocoes = heroi.adicionar_item("pocao_cura")
    achado = f"[{COBRE_CACADOR} Peças de Cobre]"
    if pocoes:
        achado += f" e [1 {itens.nome('pocao_cura')}]"
    ui.narrar(f"Na bolsa do caçador você encontra {achado}.")
    _ganhar_xp(heroi, inimigo.xp_recompensa)
    ui.pausar()
    return None


def _bastiao_oco(heroi):
    ui.narrar("Algo atravessa os arbustos sem desviar de nada.")
    ui.narrar("A farda você reconhece antes do rosto. As veias negras cobrem tudo.")
    ui.narrar('\nBastião: "Por que... você me deixou...?"')
    ui.narrar("É a última coisa humana que sai da boca dele. Ele já está em cima de você.")
    ui.pausar("(Pressione ENTER para se defender!)")
    inimigo, destino = _combater(heroi, "bastiao_oco", "bastiao_oco_derrotado")
    if destino:
        return destino
    ui.narrar("Entre as cinzas fica a couraça, ainda inteira.")
    if heroi.adicionar_item("couraca_guarda"):
        ui.mostrar(
            f"Você recebeu: {itens.nome('couraca_guarda')} "
            f"({itens.descricao('couraca_guarda')})."
        )
    _ganhar_xp(heroi, inimigo.xp_recompensa)
    ui.pausar()
    return None


def cena_fogueira_elara(heroi):
    if not heroi.progresso.get("fogueira_alcancada"):
        _chegar_na_fogueira(heroi)

    while True:
        ui.limpar()
        ui.cabecalho("A FOGUEIRA DE ELARA")
        ui.mostrar(f" {heroi.nome}: {heroi.vida}/{heroi.vida_maxima} HP | "
                   f"{heroi.mana}/{heroi.mana_maxima} MP")
        escolha = ui.escolher(
            None,
            {
                "1": "Reacender o fogo e descansar (Recupera HP/MP e salva)",
                "2": "Reler o bilhete",
                "3": "Examinar a adaga",
                "4": "Menu do Personagem",
                "5": "Seguir para a ponte",
            },
        )
        if escolha == "1":
            _descansar(heroi)
        elif escolha == "2":
            _ler_bilhete()
            ui.pausar()
        elif escolha == "3":
            _examinar_adaga(heroi)
        elif escolha == "4":
            menu_personagem_livre(heroi, "fogueira_elara")
        else:
            return "ponte"


def _chegar_na_fogueira(heroi):
    ui.limpar()
    ui.narrar("As árvores se abrem numa clareira. No centro, uma fogueira recém-apagada.")
    ui.narrar("As brasas ainda estão mornas. Quem esteve aqui saiu há pouco.")
    ui.narrar("Num tronco, uma adaga prende um bilhete.\n")
    _ler_bilhete()
    heroi.progresso["fogueira_alcancada"] = True
    if heroi.adicionar_item("pocao_cura"):
        ui.mostrar(f"\nAo pé do tronco, Elara deixou 1 {itens.nome('pocao_cura')}.")
    _ganhar_xp(heroi, XP_FOGUEIRA)
    salvar_jogo(heroi, "fogueira_elara")
    ui.pausar()


def _ler_bilhete():
    for linha in BILHETE:
        ui.narrar(linha)


def _descansar(heroi):
    heroi.vida = heroi.vida_maxima
    heroi.mana = heroi.mana_maxima
    ui.narrar("\nVocê sopra as brasas e dorme um pouco ao lado do fogo. HP e MP restaurados.")
    if salvar_jogo(heroi, "fogueira_elara"):
        ui.mostrar("Jogo salvo.")
    else:
        ui.mostrar("Não foi possível gravar o arquivo de save.")
    ui.pausar()


def _examinar_adaga(heroi):
    ui.narrar("\nNo cabo está gravado o corvo dos Vigilantes. Embaixo dele, as suas iniciais.")
    if not obter_fragmento(heroi, "adaga_elara"):
        ui.pausar()


def cena_ponte(heroi):
    """Provisória: a Ponte da Península (§1.5) ainda não foi implementada."""
    while True:
        ui.limpar()
        ui.cabecalho("A PONTE DA PENÍNSULA")
        ui.mostrar("[Fim do conteúdo atual: a Ponte chega na próxima atualização.]")
        escolha = ui.escolher(
            None,
            {
                "1": "Voltar à fogueira",
                "2": "Menu do Personagem",
                "3": "Encerrar a jornada por aqui",
            },
        )
        if escolha == "1":
            return "fogueira_elara"
        if escolha == "3":
            return "fim_de_jogo"
        menu_personagem_livre(heroi, "ponte")
