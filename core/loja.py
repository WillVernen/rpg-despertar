import time

from core import ui
from core.dados import moedas
from core.dados.itens import ITENS
from core.dados.loja import ESTOQUE_COLECIONADOR

ANEL = "anel_emblema_apagado"
FICHA = "ficha_cobre"


def colecionador_presente(heroi):
    """O Colecionador some do hub quando o herói sai da cabana de Bastião."""
    return not heroi.progresso.get("cabana_concluida")


def estoque_restante(heroi, item_id):
    """Unidades que ainda dá para comprar (contador em `progresso["loja_comprados"]`)."""
    if ITENS[item_id]["tipo"] == "equipamento" and heroi.possui(item_id):
        return 0
    comprados = heroi.progresso.get("loja_comprados", {}).get(item_id, 0)
    return max(0, ESTOQUE_COLECIONADOR[item_id] - comprados)


def comprar(heroi, item_id):
    """
    Compra uma unidade. Devolve "ok", "sem_estoque", "sem_espaco" ou "sem_dinheiro".

    Equipamento melhor que o do slot já é equipado; senão fica na mochila.
    """
    if estoque_restante(heroi, item_id) == 0:
        return "sem_estoque"
    if heroi.espaco_na_pilha(item_id) == 0:
        return "sem_espaco"
    if not heroi.gastar_dinheiro(ITENS[item_id]["preco"]):
        return "sem_dinheiro"
    comprados = heroi.progresso.setdefault("loja_comprados", {})
    comprados[item_id] = comprados.get(item_id, 0) + 1
    heroi.adicionar_item(item_id)
    if ITENS[item_id]["tipo"] == "equipamento":
        atual = heroi.equipado(ITENS[item_id]["slot"])
        defesa_atual = ITENS[atual]["bonus"].get("defesa", 0) if atual else 0
        if ITENS[item_id]["bonus"].get("defesa", 0) > defesa_atual:
            heroi.equipar(item_id)
    return "ok"


def vender_anel(heroi):
    """Troca o anel (do dedo ou da mochila) pelo pagamento e pela Ficha de Cobre."""
    if heroi.equipado("acessorio") == ANEL:
        heroi.desequipar("acessorio")
    heroi.remover_item(ANEL)
    heroi.adicionar_dinheiro(ITENS[ANEL]["preco_venda"])
    heroi.adicionar_item(FICHA)
    heroi.progresso["anel_vendido"] = True
    heroi.progresso["sombras_alertadas"] = True


def _rotulo_compra(heroi, item_id):
    item = ITENS[item_id]
    if item["tipo"] == "equipamento":
        efeito = f"Defesa +{item['bonus']['defesa']}"
    else:
        efeito = f"Recupera {item['valor']} {'HP' if item['tipo'] == 'cura' else 'MP'}"
    restam = estoque_restante(heroi, item_id)
    estoque = f"restam {restam}" if restam else "esgotado"
    return (
        f"Comprar [{item['nome']}] ({efeito}) - "
        f"Custo: {moedas.formatar(item['preco'])} [{estoque}]"
    )


def mercador_floresta(heroi):
    ui.limpar()
    ui.narrar(
        "Uma figura encurvada, coberta por um manto de retalhos, está sentada sobre um tronco."
    )
    ui.narrar(
        "Seu rosto está oculto nas sombras do capuz. Ele expõe algumas mercadorias em um pano velho."
    )
    ui.narrar(f"- 'Ora, ora... {ui.g(heroi, 'um', 'uma')} sobrevivente das profundezas. O que deseja comprar?'")
    time.sleep(5)

    while True:
        ui.limpar()
        ui.cabecalho("MERCADOR ERRANTE (O COLECIONADOR)")
        ui.mostrar(f" Seu dinheiro: {moedas.formatar(heroi.dinheiro)}")

        opcoes = {}
        for item_id in ESTOQUE_COLECIONADOR:
            opcoes[str(len(opcoes) + 1)] = (item_id, _rotulo_compra(heroi, item_id))
        # O mercador faz uma oferta tentadora pelo anel se o jogador o tiver
        if heroi.possui(ANEL):
            opcoes[str(len(opcoes) + 1)] = (
                "vender_anel",
                f"Vender [{ITENS[ANEL]['nome']}] - Ele oferece: "
                f"{moedas.formatar(ITENS[ANEL]['preco_venda'])}!",
            )
        opcoes["0"] = ("sair", "Sair da Loja")

        escolha = ui.escolher(
            None, {chave: rotulo for chave, (_, rotulo) in opcoes.items()}, prompt="Faça sua escolha: "
        )
        acao = opcoes[escolha][0]

        if acao in ESTOQUE_COLECIONADOR:
            resultado = comprar(heroi, acao)
            if resultado == "ok":
                ui.mostrar(f"\nVocê comprou: {ITENS[acao]['nome']}!")
                if heroi.equipado("armadura") == acao:
                    ui.mostrar(f"Equipado. Sua Defesa agora é {heroi.calcular_defesa()}.")
            elif resultado == "sem_estoque":
                ui.mostrar("\n- 'Esse acabou. Não fabrico mais, viajante.'")
            elif resultado == "sem_espaco":
                ui.mostrar("\n- 'Sua bolsa já está cheia disso, viajante.'")
            else:
                ui.mostrar("\n- 'Sem moedas suficientes, viajante. Não faço caridade.'")
            ui.pausar()

        elif acao == "vender_anel":
            ui.limpar()
            ui.narrar("O mercador estica uma mão ossuda e trêmula em direção ao anel.")
            ui.narrar("- 'Essa relíquia... não pertence a você. Deixe comigo e seja rico.'")

            if ui.ler("\nTem certeza que deseja vender o Anel? (s/n): ").lower() == "s":
                vender_anel(heroi)
                ui.mostrar(
                    f"\nVocê vendeu o Anel e recebeu {moedas.formatar(ITENS[ANEL]['preco_venda'])}!"
                )
                ui.narrar("Ele fecha seus dedos em torno de uma Ficha de Cobre com um olho gravado.")
                ui.narrar("- 'Um recibo. Volte e eu lhe faço um preço especial... hehehe.'")
            else:
                ui.mostrar("\nVocê recua com o anel. O mercador resmunga em frustração.")
            ui.pausar()

        else:
            ui.narrar("\n- 'Até a próxima... se houver uma próxima.'")
            time.sleep(3)
            break
