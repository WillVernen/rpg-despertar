from core import save, ui, utils
from core.dados import arte
from core.dados.creditos import CREDITOS
from core.opcoes import salvar_opcoes

OPCOES_TITULO = {
    "1": "Novo Jogo",
    "2": "Carregar Jogo",
    "3": "Opções",
    "4": "Créditos",
    "5": "Sair",
}


def menu_principal():
    while True:
        ui.limpar()
        ui.mostrar()
        ui.mostrar_arte(arte.TITULO, "titulo")
        ui.mostrar()
        escolha = ui.escolher(None, OPCOES_TITULO, prompt="O que você deseja fazer? (1-5): ")

        if escolha == "1":
            return "novo_jogo"
        elif escolha == "2":
            return "carregar_jogo"
        elif escolha == "3":
            menu_opcoes()
        elif escolha == "4":
            tela_creditos()
        else:
            return "sair"


# --- Opções ---


def _nome_velocidade():
    return next(
        (nome for nome, valor in utils.OPCOES_VELOCIDADE.values() if valor == utils.VELOCIDADE_TEXTO),
        "Personalizada",
    )


def menu_opcoes():
    while True:
        ui.limpar()
        cores = "Ligadas" if ui.cores_ligadas() else "Desligadas"
        escolha = ui.escolher(
            "OPÇÕES",
            {
                "1": f"Velocidade do texto: {_nome_velocidade()}",
                "2": f"Cores: {cores}",
                "0": "Voltar",
            },
        )
        if escolha == "0":
            return
        if escolha == "1":
            _menu_velocidade()
        else:
            ui.definir_cores(not ui.cores_ligadas())
        salvar_opcoes()


def _menu_velocidade():
    ui.limpar()
    opcoes = {chave: nome for chave, (nome, _) in utils.OPCOES_VELOCIDADE.items()}
    opcoes["0"] = "Voltar"
    escolha = ui.escolher("VELOCIDADE DO TEXTO", opcoes, prompt="Escolha a velocidade do texto: ")
    if escolha == "0":
        return
    utils.definir_velocidade_texto(utils.OPCOES_VELOCIDADE[escolha][1])
    ui.narrar("Assim o texto vai aparecer durante o jogo.")
    ui.pausar()


# --- Espaços de save ---


def escolher_slot(titulo, novo_jogo=False):
    """
    Mostra os 3 espaços e devolve o escolhido (int) ou None para voltar.
    Em `novo_jogo`, pede confirmação antes de sobrescrever um espaço ocupado.
    """
    while True:
        ui.limpar()
        opcoes = {str(slot): f"Espaço {slot}: {save.descrever_slot(slot)}" for slot in save.SLOTS}
        opcoes["0"] = "Voltar"
        escolha = ui.escolher(titulo, opcoes)
        if escolha == "0":
            return None
        slot = int(escolha)
        if not novo_jogo or not save.slot_ocupado(slot):
            return slot
        resposta = ui.ler(f"\nO Espaço {slot} já tem uma jornada. Apagar e começar outra? (s/N): ")
        if resposta.lower() == "s":
            return slot


# --- Telas ---


def tela_creditos():
    ui.limpar()
    ui.mostrar()
    ui.mostrar_arte(arte.ORNAMENTO, "titulo")
    for titulo, linhas in CREDITOS:
        ui.mostrar()
        ui.mostrar(ui.cor(titulo.center(ui.LARGURA).rstrip(), "destaque"))
        for linha in linhas:
            ui.narrar(linha.center(ui.LARGURA).rstrip())
    ui.mostrar()
    ui.mostrar_arte(arte.ORNAMENTO, "titulo")
    ui.pausar("(Pressione ENTER para voltar)")


def tela_game_over():
    ui.limpar()
    ui.mostrar("\n")
    ui.mostrar_arte(arte.GAME_OVER, "perigo")
    ui.ler("\nPressione ENTER para voltar ao Menu Principal.")
