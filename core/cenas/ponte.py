"""
A Ponte da Península: o Arconte, Heitor Cinzalume e o fim do Capítulo 1 (ROTEIRO §1.5).

Flags em `progresso`: `arconte_visto`, `resposta_arconte` ("verdade" | "quem" |
"silencio"), `heitor_derrotado`, `ouviu_heitor` e `capitulo_1_concluido`.
"""

from core import ui
from core.cenas.comum import menu_personagem_livre
from core.combate import iniciar_combate
from core.dados import arte, itens, moedas
from core.dados.inimigos import criar_inimigo
from core.narrativa import obter_fragmento

OURO_HEITOR = 60
RECOMPENSAS_HEITOR = ["chave_base_farol", "espada_longa_aco"]

RESPOSTAS_ARCONTE = {
    "1": ("verdade", '"Eu quero a verdade."', 'Arconte: "A verdade. Você dizia isso também, antes."'),
    "2": ("quem", '"Quem é você?"', 'Arconte: "Ah. Então tiraram até isso de você."'),
    "3": ("silencio", "(Ficar em silêncio)", 'Arconte: "O mesmo silêncio de sempre. Pelo menos isso ficou."'),
}


def cena_ponte(heroi):
    if heroi.progresso.get("heitor_derrotado"):
        return "fim_capitulo_1"

    ui.limpar()
    ui.cabecalho("A PONTE DA PENÍNSULA")
    if heroi.progresso.get("arconte_visto"):
        ui.narrar("O feixe do Farol continua varrendo a ponte.")
        ui.narrar("Heitor espera no mesmo lugar. Ele não deu um passo para te seguir.")
    else:
        _chegada()
        _arconte(heroi)
        _heitor_acusa(heroi)

    while True:
        escolha = ui.escolher(
            None,
            {"1": "Enfrentar Heitor", "2": "Menu do Personagem", "3": "Voltar à fogueira"},
        )
        if escolha == "1":
            return _lutar(heroi)
        if escolha == "3":
            return "fogueira_elara"
        menu_personagem_livre(heroi, "ponte")
        ui.limpar()


def _chegada():
    ui.narrar("Uma ponte de pedra atravessa um abismo de névoa. Do outro lado fica a península,")
    ui.narrar("e nela a torre do Farol. O feixe de luz varre a ponte devagar, de ponta a ponta.")
    ui.narrar("\nNa entrada, caída entre as pedras, está a bainha da adaga de Elara. Tem sangue nela.")
    ui.narrar("Ela esteve aqui. Não está mais.")
    ui.pausar()


def _arconte(heroi):
    ui.limpar()
    ui.narrar("No meio da ponte há duas figuras.")
    ui.narrar("Uma é um homem de armadura chamuscada, com uma alabarda e uma lanterna.")
    ui.narrar("A outra é alta, de túnica cinza. A pele dela brilha por dentro, como um filamento.")
    ui.narrar("O feixe do Farol a atravessa sem fazer sombra. Não há ninguém ali: é uma projeção.")
    aluno = ui.g(heroi, "o mais teimoso dos meus alunos", "a mais teimosa das minhas alunas")
    ui.narrar(f'\nArconte: "{heroi.nome}. Você sempre foi {aluno}."')
    ui.narrar('Arconte: "Eu lhe dei paz. Por que voltou para buscar a dor?"')

    escolha = ui.escolher(None, {chave: texto for chave, (_, texto, _) in RESPOSTAS_ARCONTE.items()})
    resposta_id, texto, resposta = RESPOSTAS_ARCONTE[escolha]
    heroi.progresso["resposta_arconte"] = resposta_id
    if resposta_id != "silencio":
        ui.mostrar(f"\nVocê: {texto}")
    ui.narrar(f"\n{resposta}")

    if heroi.progresso.get("sombras_alertadas"):
        ui.narrar('Arconte: "O Colecionador foi pontual, como sempre."')
    ui.narrar('Arconte: "O Farol precisa de mim mais do que você."')
    ui.narrar(f'Arconte: "Heitor, {ui.g(heroi, "ele", "ela")} é seu. Você esperou tempo suficiente."')
    ui.narrar("\nO feixe passa outra vez, e a projeção se desfaz na luz.")
    heroi.progresso["arconte_visto"] = True
    ui.pausar()


def _heitor_acusa(heroi):
    ui.limpar()
    ui.narrar("O homem de armadura dá um passo à frente. É Heitor Cinzalume, o Sentinela da Ponte.")
    traidor = ui.g(heroi, "Traidor", "Traidora")
    ui.narrar(f'\nHeitor: "Então o soro falhou... Você voltou para terminar o que começou, {traidor}?"')
    ui.narrar('Heitor: "Meus homens ainda gritam na névoa. Todos os dias."')


def _lutar(heroi):
    heitor = criar_inimigo("heitor")
    resultado = iniciar_combate(heroi, heitor)
    if resultado == "fuga":
        ui.limpar()
        ui.narrar("Você recua pela ponte até a névoa esconder Heitor. Ele não te segue.")
        ui.pausar()
        return "fogueira_elara"
    if resultado != "vitoria":
        return "derrota"

    heroi.progresso["heitor_derrotado"] = True
    _desfecho(heroi)
    _recompensas(heroi, heitor)
    _fim_do_capitulo(heroi)
    return "fim_capitulo_1"


def _desfecho(heroi):
    ui.limpar()
    ui.narrar("Heitor está de joelhos. A alabarda caiu longe da mão dele.")
    ui.narrar("Ele levanta o rosto e espera o último golpe.")
    escolha = ui.escolher(None, {"1": "Acabar com ele", "2": "Ouvir o que ele tem a dizer"})
    if escolha == "1":
        ui.narrar("\nVocê não dá tempo a ele. O corpo vira cinza antes de tocar a pedra.")
        ui.pausar()
        return
    heroi.progresso["ouviu_heitor"] = True
    ui.narrar('\nHeitor: "Você jurou que a comporta era segura..."')
    ui.narrar('Heitor: "Eu acreditei em você."')
    ui.narrar("Ele se desfaz em cinzas, e o vento leva tudo para a névoa.")
    if not obter_fragmento(heroi, "palavras_heitor"):
        ui.pausar()


def _recompensas(heroi, heitor):
    ui.limpar()
    ui.narrar("Nas cinzas ficam uma chave pesada e a espada longa que ele trazia nas costas.")
    heroi.adicionar_dinheiro(OURO_HEITOR)
    ui.mostrar(f"Você recebeu: {moedas.formatar(OURO_HEITOR)}.")
    for item_id in RECOMPENSAS_HEITOR:
        if heroi.adicionar_item(item_id):
            ui.mostrar(f"Você recebeu: {itens.nome(item_id)}.")
    for msg in heroi.ganhar_xp(heitor.xp_recompensa):
        ui.mostrar(msg)
    ui.pausar()


def _fim_do_capitulo(heroi):
    ui.limpar()
    ui.narrar("Você atravessa a ponte. A torre do Farol cresce à sua frente.")
    ui.narrar("Você dá o primeiro passo em direção a ela, e a luz branca do topo se apaga.")
    ui.narrar("Por um instante, só há escuro.")
    ui.narrar("Então ela volta a acender, vermelha, cor de sangue.")
    ui.mostrar()
    ui.mostrar_arte(arte.FAROL_VERMELHO, "perigo")
    ui.narrar("\nAo longe, um sino começa a tocar. Começa o expurgo.")
    heroi.progresso["capitulo_1_concluido"] = True
    ui.pausar()


def cena_fim_capitulo_1(heroi):
    """Provisória até o Capítulo 2: o save fica parado aqui."""
    while True:
        ui.limpar()
        ui.mostrar_arte(arte.FIM, "titulo")
        ui.cabecalho("FIM DO CAPÍTULO 1")
        ui.mostrar("O Capítulo 2 chega numa próxima atualização. Seu progresso está salvo.")
        escolha = ui.escolher(
            None, {"1": "Menu do Personagem", "2": "Encerrar a jornada por aqui"}
        )
        if escolha == "2":
            return "fim_de_jogo"
        menu_personagem_livre(heroi, "fim_capitulo_1")
