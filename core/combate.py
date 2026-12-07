import time
import random
from core import ui
from core.dados import itens, moedas
from core.dados.habilidades import HABILIDADES
from core.dados.inimigos import ACAO_PADRAO

ACOES_COMBATE = {
    "1": "Atacar",
    "2": "Habilidade / Magia",
    "3": "Defender",
    "4": "Usar Item",
    "5": "Fugir",
    "6": "Verificar Status (Ação Livre)",
    "7": "Analisar Inimigo (gasta o turno)",
}

VOLTAR_BATALHA = "(Pressione ENTER para voltar à batalha)"

VARIACAO_DANO = 0.15  # ±15% em todo golpe
MULT_CRITICO = 1.5
REDUCAO_DEFENDER = 0.5  # Defender corta metade do próximo golpe inimigo
MANA_DEFENDER = 0.10  # e recupera 10% da mana máxima
SANGRAMENTO_FRACAO = 0.05  # dano por rodada: 5% da vida máxima, ignora defesa

ELEMENTOS = {"fisico": "físico", "fogo": "fogo", "sombra": "sombra"}
STATUS = {"sangramento": "Sangrando", "atordoado": "Atordoado"}
ATRIBUTOS = {
    "ataque": lambda p: p.calcular_ataque(),
    "poder": lambda p: p.calcular_poder(),
}


# --- regras puras (sem I/O; usadas pelo jogo e por tools/simular.py) ---


def rolar_dano(valor, chance_critico=0.0, rng=random):
    """Aplica a variação de ±15% e testa o crítico. Devolve (dano, critico)."""
    dano = valor * rng.uniform(1 - VARIACAO_DANO, 1 + VARIACAO_DANO)
    critico = rng.random() < chance_critico
    if critico:
        dano *= MULT_CRITICO
    return max(1, round(dano)), critico


def afinidade(alvo, elemento):
    """Multiplicador do alvo contra o elemento: > 1 fraqueza, < 1 resistência."""
    return getattr(alvo, "afinidades", {}).get(elemento, 1.0)


def fraquezas_e_resistencias(alvo):
    """Devolve ([fraquezas], [resistências]) com os nomes dos elementos."""
    fraquezas = [ELEMENTOS[e] for e in ELEMENTOS if afinidade(alvo, e) > 1]
    resistencias = [ELEMENTOS[e] for e in ELEMENTOS if afinidade(alvo, e) < 1]
    return fraquezas, resistencias


def golpear(
    atacante, alvo, valor=None, ignorar_defesa=False, reducao=0.0, elemento="fisico", rng=random
):
    """Rola o dano de `atacante` (ou de `valor`) e aplica em `alvo`. Devolve (dano_causado, critico)."""
    if valor is None:
        valor = atacante.calcular_ataque()
    dano, critico = rolar_dano(valor * afinidade(alvo, elemento), atacante.chance_critico, rng)
    if reducao:
        dano = max(1, round(dano * (1 - reducao)))
    return alvo.receber_dano(dano, ignorar_defesa=ignorar_defesa), critico


def valor_habilidade(heroi, habilidade):
    """Dano ou cura base da habilidade: atributo × multiplicador."""
    atributo = ATRIBUTOS[habilidade["atributo"]](heroi)
    return max(1, round(atributo * habilidade.get("multiplicador", 1.0)))


def usar_habilidade(heroi, alvo, habilidade, rng=random):
    """Aplica a habilidade (a mana já deve ter sido paga).

    Devolve {"dano", "critico", "cura", "status"} — status é o id aplicado no alvo, ou None.
    """
    valor = valor_habilidade(heroi, habilidade)
    if habilidade["tipo"] == "cura":
        if habilidade.get("purificar"):
            heroi.status.clear()
        return {"dano": 0, "critico": False, "cura": heroi.curar(valor), "status": None}
    dano, critico = golpear(
        heroi,
        alvo,
        valor,
        ignorar_defesa=habilidade.get("ignorar_defesa", False),
        elemento=habilidade.get("elemento", "fisico"),
        rng=rng,
    )
    status = None
    if alvo.esta_vivo() and aplicar_status(alvo, habilidade.get("status"), rng):
        status = habilidade["status"]["id"]
    return {"dano": dano, "critico": critico, "cura": 0, "status": status}


# --- status (sangramento, atordoado) ---


def aplicar_status(alvo, efeito, rng=random):
    """Testa a chance e aplica o efeito {"id", "turnos", "chance"}. Não acumula: renova a duração."""
    if not efeito:
        return False
    if efeito.get("chance", 1.0) < 1 and rng.random() >= efeito["chance"]:
        return False
    alvo.status[efeito["id"]] = max(alvo.status.get(efeito["id"], 0), efeito["turnos"])
    return True


def _consumir_status(personagem, status_id):
    personagem.status[status_id] -= 1
    if personagem.status[status_id] <= 0:
        del personagem.status[status_id]


def perde_a_vez(personagem):
    """Se estiver atordoado, consome o atordoamento e devolve True."""
    if personagem.status.get("atordoado"):
        _consumir_status(personagem, "atordoado")
        return True
    return False


def sangrar(personagem):
    """Dano de sangramento do fim da rodada. Devolve o dano (0 se não sangra)."""
    if not personagem.status.get("sangramento") or not personagem.esta_vivo():
        return 0
    _consumir_status(personagem, "sangramento")
    dano = max(1, round(personagem.vida_maxima * SANGRAMENTO_FRACAO))
    return personagem.receber_dano(dano, ignorar_defesa=True)


def defender(heroi):
    """Recupera parte da mana. A redução de dano é aplicada no golpe inimigo seguinte."""
    recuperada = min(int(heroi.mana_maxima * MANA_DEFENDER), heroi.mana_maxima - heroi.mana)
    heroi.mana += recuperada
    return recuperada


def acoes_do_inimigo(inimigo):
    return getattr(inimigo, "acoes", None) or [ACAO_PADRAO]


def escolher_acao_inimigo(inimigo, rng=random):
    """Sorteia a próxima ação do inimigo pelos pesos."""
    acoes = acoes_do_inimigo(inimigo)
    sorteio = rng.random() * sum(acao["peso"] for acao in acoes)
    for acao in acoes:
        sorteio -= acao["peso"]
        if sorteio < 0:
            return acao
    return acoes[-1]


def executar_acao_inimigo(inimigo, heroi, acao, reducao=0.0, rng=random):
    """Aplica a ação sorteada no herói. Devolve (dano_causado, critico)."""
    valor = inimigo.calcular_ataque() * acao.get("multiplicador", 1.0)
    return golpear(
        inimigo,
        heroi,
        valor,
        ignorar_defesa=acao.get("ignorar_defesa", False),
        reducao=reducao,
        elemento=acao.get("elemento", "fisico"),
        rng=rng,
    )


def resolver_turno_inimigo(inimigo, heroi, acao, defendendo=False, rng=random):
    """Vez do inimigo: perde a vez se atordoado; senão golpeia e tenta aplicar o status da ação
    (a guarda de quem defende impede o status).

    Devolve {"atordoado", "dano", "critico", "status", "status_bloqueado"}.
    """
    resultado = {
        "atordoado": False,
        "dano": 0,
        "critico": False,
        "status": None,
        "status_bloqueado": False,
    }
    if perde_a_vez(inimigo):
        resultado["atordoado"] = True
        return resultado
    reducao = REDUCAO_DEFENDER if defendendo else 0.0
    resultado["dano"], resultado["critico"] = executar_acao_inimigo(
        inimigo, heroi, acao, reducao=reducao, rng=rng
    )
    efeito = acao.get("status")
    if efeito and heroi.esta_vivo():
        if defendendo:
            resultado["status_bloqueado"] = True
        elif aplicar_status(heroi, efeito, rng):
            resultado["status"] = efeito["id"]
    return resultado


def _txt_critico(critico):
    return " CRÍTICO!" if critico else ""


def _txt_afinidade(alvo, elemento):
    fator = afinidade(alvo, elemento)
    if fator > 1:
        return " Você acerta um ponto fraco!"
    if fator < 1:
        return " A criatura resiste ao golpe."
    return ""


def _txt_status(personagem):
    if not personagem.status:
        return ""
    return " [" + ", ".join(STATUS[s] for s in personagem.status) + "]"


def _txt_fraquezas(inimigo):
    fraquezas, resistencias = fraquezas_e_resistencias(inimigo)
    return (
        f"Fraquezas: {', '.join(fraquezas) or 'nenhuma aparente'} | "
        f"Resistências: {', '.join(resistencias) or 'nenhuma aparente'}"
    )


def iniciar_combate(heroi, inimigo, batalha_tutorial=False, emboscada=False):
    """Conduz a luta. Devolve "vitoria", "derrota" ou "fuga". Status somem ao fim da luta."""
    heroi.status.clear()
    try:
        return _lutar(heroi, inimigo, batalha_tutorial, emboscada)
    finally:
        heroi.status.clear()


def _lutar(heroi, inimigo, batalha_tutorial, emboscada):
    ui.limpar()

    nome_inimigo_display = inimigo.nome_exibido()

    if emboscada:
        ui.narrar(f"Você salta das sombras e embosca o(a) {nome_inimigo_display}!")
        dano_causado, critico = golpear(heroi, inimigo)
        arma_nome = _nome_equipado(heroi.equipado("arma"), "mãos livres")
        ui.narrar(
            f"Seu ataque surpresa com a {arma_nome} causa {dano_causado} de dano imediato!"
            + _txt_critico(critico)
            + _txt_afinidade(inimigo, "fisico")
        )
        time.sleep(1)
    else:
        ui.narrar(
            f"Um(a) {nome_inimigo_display} surge das sombras e bloqueia o seu caminho!"
        )

    turno = 1
    intencao = escolher_acao_inimigo(inimigo)

    while heroi.esta_vivo() and inimigo.esta_vivo():
        nome_inimigo_display = inimigo.nome_exibido()

        ui.mostrar()
        ui.cabecalho(f"TURNO {turno}")
        ui.mostrar(
            f" {heroi.nome}: {heroi.vida}/{heroi.vida_maxima} HP | "
            f"{heroi.mana}/{heroi.mana_maxima} MP{_txt_status(heroi)}"
        )
        if inimigo.analisado:
            ui.mostrar(
                f" {inimigo.nome}: {inimigo.vida}/{inimigo.vida_maxima} HP{_txt_status(inimigo)}"
            )
            ui.mostrar(f" {_txt_fraquezas(inimigo)}")
        else:
            ui.mostrar(f" {nome_inimigo_display}: ???/??? HP{_txt_status(inimigo)}")
        ui.separador()
        ui.mostrar(f" > {intencao['intencao']}")

        turno_gasto = False
        defendendo = False

        if perde_a_vez(heroi):
            escolha = None
            ui.narrar("Sua cabeça ainda gira com o impacto. Você não consegue agir neste turno!")
            turno_gasto = True
        else:
            escolha = ui.escolher(
                None,
                ACOES_COMBATE,
                prompt="Escolha sua ação (1-7): ",
                msg_invalida="Ação inválida. A tensão atrapalha sua mente.",
            )
            ui.limpar()

        if escolha == "1":
            dano_causado, critico = golpear(heroi, inimigo)
            arma_nome = _nome_equipado(heroi.equipado("arma"), "mãos livres")
            ui.narrar(
                f"Você ataca o(a) {nome_inimigo_display} com sua {arma_nome} e causa {dano_causado} de dano!"
                + _txt_critico(critico)
                + _txt_afinidade(inimigo, "fisico")
            )
            turno_gasto = True

        elif escolha == "2":
            if not heroi.habilidades:
                ui.mostrar("Você ainda não aprendeu nenhuma habilidade.")
                ui.pausar(VOLTAR_BATALHA)
                continue

            opcoes = {
                str(i + 1): f"{HABILIDADES[hab_id]['nome']} ({HABILIDADES[hab_id]['custo_mp']} MP)"
                for i, hab_id in enumerate(heroi.habilidades)
            }
            opcoes["0"] = "Voltar"
            hab_escolha = ui.escolher(
                "SUAS HABILIDADES", opcoes, prompt="Escolha a habilidade: "
            )
            ui.limpar()

            if hab_escolha == "0":
                ui.mostrar("Ação cancelada.")
                continue

            detalhes = HABILIDADES[heroi.habilidades[int(hab_escolha) - 1]]
            nome_hab = detalhes["nome"]

            if heroi.mana < detalhes["custo_mp"]:
                ui.mostrar(
                    f"MP insuficiente! {nome_hab} requer {detalhes['custo_mp']} MP."
                )
                continue

            heroi.mana -= detalhes["custo_mp"]
            turno_gasto = True
            resultado = usar_habilidade(heroi, inimigo, detalhes)

            if detalhes["tipo"] == "cura":
                ui.narrar(
                    f"Você foca sua energia e usa {nome_hab}! Recuperou {resultado['cura']} HP!"
                    + (" Seu corpo se livra das condições." if detalhes.get("purificar") else "")
                )
            else:
                elemento = detalhes.get("elemento", "fisico")
                ui.narrar(
                    f"Você usa {nome_hab}! O golpe de {ELEMENTOS[elemento]} causa "
                    f"{resultado['dano']} de dano!"
                    + _txt_critico(resultado["critico"])
                    + _txt_afinidade(inimigo, elemento)
                )
                if resultado["status"] == "atordoado":
                    ui.narrar(f"O(A) {nome_inimigo_display} cambaleia, atordoado(a)!")

        elif escolha == "3":
            defendendo = True
            mana = defender(heroi)
            texto = "Você firma os pés e ergue a guarda, à espera do próximo golpe."
            if mana:
                texto += f" Respira fundo e recupera {mana} MP."
            ui.narrar(texto)
            turno_gasto = True

        elif escolha == "5":
            if batalha_tutorial:
                ui.narrar(
                    "Você tenta correr, mas as paredes estreitas e a escuridão bloqueiam sua fuga!"
                )
                ui.narrar("Esta é uma luta pela sobrevivência. Fugir não é uma opção!")
                turno_gasto = True
            else:
                ui.narrar(
                    "Você dá as costas para o perigo e tenta correr desesperadamente..."
                )
                time.sleep(1)

                if random.randint(1, 100) <= 50:
                    ui.narrar(
                        "Você consegue despistar a criatura e escapar com vida... desta vez!"
                    )
                    time.sleep(2)
                    return "fuga"
                ui.narrar(
                    f"O(A) {nome_inimigo_display} é mais rápido e bloqueia sua rota de fuga!"
                )
                turno_gasto = True

        elif escolha == "4":
            lista = heroi.listar_inventario()
            if not lista:
                ui.mostrar("Seu inventário está vazio.")
                ui.pausar(VOLTAR_BATALHA)
                continue

            opcoes = {str(i + 1): rotulo for i, (_, rotulo) in enumerate(lista)}
            opcoes["0"] = "Cancelar"
            escolha_item = ui.escolher(
                "INVENTÁRIO", opcoes, prompt="Escolha o número do item: "
            )

            if escolha_item == "0":
                ui.mostrar("Ação cancelada.")
                continue

            item_id = lista[int(escolha_item) - 1][0]
            if not heroi.pode_usar_item(item_id):
                ui.narrar(heroi.usar_item(item_id))
                ui.pausar(VOLTAR_BATALHA)
                continue
            ui.narrar(heroi.usar_item(item_id))
            turno_gasto = True

        elif escolha == "6":
            mostrar_status(heroi)
            ui.pausar(VOLTAR_BATALHA)
            continue

        elif escolha == "7":
            inimigo.analisado = True
            nome_inimigo_display = inimigo.nome
            ui.mostrar("\n--- ANALISANDO O INIMIGO ---")
            ui.mostrar("Você baixa a guarda por um instante e estuda a criatura com atenção.")
            ui.mostrar(f"É um(a) {inimigo.nome} (Level {inimigo.level})!")
            ui.mostrar(f"HP Atual: {inimigo.vida}/{inimigo.vida_maxima}")
            ui.mostrar(
                f"Força de Ataque: {inimigo.ataque_base} | Defesa: {inimigo.defesa_base}"
            )
            ui.mostrar(_txt_fraquezas(inimigo))
            turno_gasto = True

        if inimigo.esta_vivo() and turno_gasto:
            time.sleep(1)
            _turno_inimigo(heroi, inimigo, intencao, defendendo, nome_inimigo_display)
            intencao = escolher_acao_inimigo(inimigo)

        if turno_gasto:
            _fim_da_rodada(heroi, inimigo, nome_inimigo_display)
            turno += 1

    if heroi.esta_vivo():
        ui.narrar("\n" + inimigo.msg_derrota)
        time.sleep(3)
        return "vitoria"

    ui.narrar(
        "\nSua visão escurece... O frio do chão é a última coisa que você sente antes do fim."
    )
    time.sleep(3)
    return "derrota"


def _turno_inimigo(heroi, inimigo, intencao, defendendo, nome_inimigo_display):
    resultado = resolver_turno_inimigo(inimigo, heroi, intencao, defendendo)
    if resultado["atordoado"]:
        ui.narrar(
            f"\nO(A) {nome_inimigo_display} ainda está atordoado(a) e não consegue agir!"
        )
        return
    texto = f"\nO(A) {nome_inimigo_display} {intencao['golpe']}"
    if defendendo:
        texto += f", mas sua guarda absorve parte do impacto: {resultado['dano']} de dano."
    else:
        texto += f", causando {resultado['dano']} de dano!"
    ui.narrar(texto + _txt_critico(resultado["critico"]))
    if resultado["status"] == "sangramento":
        ui.narrar("O ferimento é fundo. Você começa a sangrar!")
    elif resultado["status"] == "atordoado":
        ui.narrar("O impacto te tira o ar e turva sua visão. Você vai perder a próxima ação!")
    elif resultado["status_bloqueado"]:
        ui.narrar("Sua guarda firme evita o pior.")
    time.sleep(1)


def _fim_da_rodada(heroi, inimigo, nome_inimigo_display):
    dano = sangrar(heroi)
    if dano:
        ui.narrar(f"Você perde {dano} HP com o sangramento.")
    dano = sangrar(inimigo)
    if dano:
        ui.narrar(f"O(A) {nome_inimigo_display} perde {dano} HP com o sangramento.")


def mostrar_status(heroi):
    ui.mostrar("\n--- SEU STATUS ---")
    ui.mostrar(
        f"Nome: {heroi.nome} | Level: {heroi.level} ({heroi.xp}/{heroi.xp_necessario} XP)"
    )
    ui.mostrar(f"Pontos de Habilidade: {heroi.pontos_habilidade}")
    ui.mostrar(f"HP: {heroi.vida}/{heroi.vida_maxima} | MP: {heroi.mana}/{heroi.mana_maxima}")
    ui.mostrar(
        f"Ataque Total: {heroi.calcular_ataque()} | Defesa: {heroi.calcular_defesa()} | "
        f"Poder: {heroi.calcular_poder()}"
    )
    if heroi.status:
        condicoes = ", ".join(f"{STATUS[s]} ({t})" for s, t in heroi.status.items())
        ui.mostrar(f"Condições: {condicoes}")
    for slot, rotulo in itens.SLOTS.items():
        ui.mostrar(f"{rotulo}: {_nome_equipado(heroi.equipado(slot), 'Nenhum')}")
    ui.mostrar(f"Dinheiro: {moedas.formatar(heroi.dinheiro)}")


def _nome_equipado(item_id, padrao):
    return itens.nome(item_id) if item_id else padrao
