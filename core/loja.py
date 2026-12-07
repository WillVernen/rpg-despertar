import time

from core import ui
from core.dados import moedas
from core.dados.itens import ITENS

ESTOQUE_CONSUMIVEIS = ["pocao_cura", "pocao_mana"]
BROQUEL = "broquel_madeira"
ANEL = "anel_emblema_apagado"


def comprar(heroi, item_id):
    """Compra uma unidade. Devolve "ok", "sem_dinheiro" ou "sem_espaco"."""
    if heroi.espaco_na_pilha(item_id) == 0:
        return "sem_espaco"
    if not heroi.gastar_dinheiro(ITENS[item_id]["preco"]):
        return "sem_dinheiro"
    heroi.adicionar_item(item_id)
    return "ok"


def vender_anel(heroi):
    """Tira o anel (do dedo ou da mochila) e recebe o pagamento."""
    if heroi.equipado("acessorio") == ANEL:
        heroi.desequipar("acessorio")
    heroi.remover_item(ANEL)
    heroi.adicionar_dinheiro(ITENS[ANEL]["preco_venda"])


def _rotulo_consumivel(item_id):
    item = ITENS[item_id]
    efeito = f"Recupera {item['valor']} {'HP' if item['tipo'] == 'cura' else 'MP'}"
    return f"Comprar [{item['nome']}] ({efeito}) - Custo: {moedas.formatar(item['preco'])}"


def mercador_floresta(heroi):
    ui.limpar()
    ui.narrar(
        "Uma figura encurvada, coberta por um manto de retalhos, está sentada sobre um tronco."
    )
    ui.narrar(
        "Seu rosto está oculto nas sombras do capuz. Ele expõe algumas mercadorias em um pano velho."
    )
    ui.narrar("- 'Ora, ora... um sobrevivente das profundezas. O que deseja comprar?'")
    time.sleep(5)

    while True:
        ui.limpar()
        ui.cabecalho("MERCADOR ERRANTE (O COLECIONADOR)")
        ui.mostrar(f" Seu dinheiro: {moedas.formatar(heroi.dinheiro)}")

        opcoes = {}
        for item_id in ESTOQUE_CONSUMIVEIS:
            opcoes[str(len(opcoes) + 1)] = (item_id, _rotulo_consumivel(item_id))
        broquel = ITENS[BROQUEL]
        opcoes[str(len(opcoes) + 1)] = (
            BROQUEL,
            f"Comprar [{broquel['nome']}] (Defesa +{broquel['bonus']['defesa']}) - "
            f"Custo: {moedas.formatar(broquel['preco'])}",
        )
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

        if acao in ESTOQUE_CONSUMIVEIS:
            resultado = comprar(heroi, acao)
            if resultado == "ok":
                ui.mostrar(f"\nVocê comprou uma {ITENS[acao]['nome']}!")
            elif resultado == "sem_espaco":
                ui.mostrar("\n- 'Sua bolsa já está cheia disso, viajante.'")
            else:
                ui.mostrar("\n- 'Sem moedas suficientes, viajante. Não faço caridade.'")
            ui.pausar()

        elif acao == BROQUEL:
            if heroi.possui(BROQUEL):
                ui.mostrar("\n- 'Você já comprou o meu único escudo, guerreiro.'")
            elif heroi.gastar_dinheiro(broquel["preco"]):
                heroi.equipar(BROQUEL)
                ui.mostrar(
                    f"\nVocê equipou o {broquel['nome']}. Sua Defesa subiu para {heroi.calcular_defesa()}!"
                )
            else:
                ui.mostrar("\n- 'Faltam moedas. Volte quando tiver fundos.'")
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
                ui.narrar("- 'Uma escolha... sábia. Hehehe...'")
            else:
                ui.mostrar("\nVocê recua com o anel. O mercador resmunga em frustração.")
            ui.pausar()

        else:
            ui.narrar("\n- 'Até a próxima... se houver uma próxima.'")
            time.sleep(3)
            break
