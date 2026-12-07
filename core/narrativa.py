"""
Sistemas narrativos: Fragmentos de Memória, diálogo com perguntas limitadas e
tela de título de capítulo.

Estado salvo em `heroi.progresso`: `fragmentos` (lista de IDs, em ordem de
obtenção) e `capitulo` (número do capítulo atual).
"""

from core import ui
from core.dados import arte
from core.dados.fragmentos import FRAGMENTOS, FRAGMENTOS_PARA_FINAL_3

# --- Fragmentos de Memória (regras puras) ---


def fragmentos_obtidos(heroi):
    return list(heroi.progresso.get("fragmentos", []))


def tem_fragmento(heroi, fragmento_id):
    return fragmento_id in heroi.progresso.get("fragmentos", [])


def total_fragmentos(heroi):
    return len(heroi.progresso.get("fragmentos", []))


def final_3_liberado(heroi):
    return total_fragmentos(heroi) >= FRAGMENTOS_PARA_FINAL_3


def registrar_fragmento(heroi, fragmento_id):
    """Marca o fragmento como obtido. Devolve False se já tinha (não conta duas vezes)."""
    if fragmento_id not in FRAGMENTOS:
        raise KeyError(f"Fragmento desconhecido: {fragmento_id}")
    lista = heroi.progresso.setdefault("fragmentos", [])
    if fragmento_id in lista:
        return False
    lista.append(fragmento_id)
    return True


def perder_fragmento(heroi, fragmento_id):
    """Remove um fragmento (ex.: o anel roubado pelo Colecionador). Devolve se tinha."""
    lista = heroi.progresso.get("fragmentos", [])
    if fragmento_id in lista:
        lista.remove(fragmento_id)
        return True
    return False


def texto_flashback(heroi, fragmento_id):
    """Linhas do flashback com o gênero do protagonista resolvido."""
    formas = {
        "Arquiteto": ui.g(heroi, "Arquiteto", "Arquiteta"),
        "arquiteto": ui.g(heroi, "arquiteto", "arquiteta"),
    }
    return [linha.format(**formas) for linha in FRAGMENTOS[fragmento_id]["flashback"]]


# --- Fragmentos de Memória (apresentação) ---


def mostrar_flashback(heroi, fragmento_id):
    ui.mostrar("\nUma dor aguda atrás dos olhos. O mundo some por um instante...\n")
    for linha in texto_flashback(heroi, fragmento_id):
        ui.narrar(ui.cor(f"  {linha}", "memoria"))
    ui.mostrar("\n...e volta. Algo em você se encaixa no lugar.")
    ui.pausar()


def obter_fragmento(heroi, fragmento_id):
    """Registra o fragmento e mostra o flashback. Se já tinha, não faz nada. Devolve se era novo."""
    if not registrar_fragmento(heroi, fragmento_id):
        return False
    mostrar_flashback(heroi, fragmento_id)
    return True


# --- Diálogo com perguntas limitadas ---


def _resolver(valor, heroi):
    return valor(heroi) if callable(valor) else valor


def dialogo_limitado(heroi, titulo, perguntas, limite, interlocutor=None, ao_perguntar=None):
    """
    O jogador escolhe até `limite` perguntas da lista; cada uma só pode ser feita uma vez.

    Cada pergunta é um dict:
      - `id`: identificador (o retorno usa os IDs, na ordem escolhida);
      - `texto`: o que o herói pergunta;
      - `resposta`: str, lista de str ou função(heroi) que devolve um dos dois;
      - `flag` (opcional): chave marcada como True em `heroi.progresso`;
      - `efeito` (opcional): função(heroi) chamada depois da resposta.
    `ao_perguntar(heroi, restantes)` (opcional) roda depois de cada pergunta, com
    quantas ainda faltam: serve para mostrar o tempo passando (ex.: a infecção de Bastião).
    """
    disponiveis = list(perguntas)
    feitas = []
    while disponiveis and len(feitas) < limite:
        restantes = limite - len(feitas)
        opcoes = {str(i): p["texto"] for i, p in enumerate(disponiveis, start=1)}
        aviso = "última pergunta" if restantes == 1 else f"{restantes} perguntas"
        ui.mostrar(f"\n(Você tem tempo para {aviso}.)")
        escolha = ui.escolher(titulo, opcoes)
        pergunta = disponiveis.pop(int(escolha) - 1)

        ui.mostrar(f'\nVocê: "{pergunta["texto"]}"\n')
        resposta = _resolver(pergunta["resposta"], heroi)
        linhas = [resposta] if isinstance(resposta, str) else resposta
        prefixo = f"{interlocutor}: " if interlocutor else ""
        for linha in linhas:
            ui.narrar(f"{prefixo}{linha}")

        if pergunta.get("flag"):
            heroi.progresso[pergunta["flag"]] = True
        if pergunta.get("efeito"):
            pergunta["efeito"](heroi)
        feitas.append(pergunta["id"])
        if ao_perguntar:
            ao_perguntar(heroi, limite - len(feitas))
        ui.pausar()
    return feitas


# --- Tela de título de capítulo ---


def iniciar_capitulo(heroi, numero, nome):
    """Registra o capítulo no progresso e mostra a tela de título."""
    heroi.progresso["capitulo"] = numero
    ui.limpar()
    ui.mostrar("\n" * 3)
    ui.mostrar_arte(arte.ORNAMENTO, "titulo")
    ui.mostrar("")
    ui.mostrar(ui.cor(f"CAPÍTULO {numero}".center(ui.LARGURA).rstrip(), "destaque"))
    ui.mostrar(ui.cor(nome.upper().center(ui.LARGURA).rstrip(), "titulo"))
    ui.mostrar("")
    ui.mostrar_arte(arte.ORNAMENTO, "titulo")
    ui.pausar()
