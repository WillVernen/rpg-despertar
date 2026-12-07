"""
Entrada e saída do jogo em um só lugar.

Por padrão usa o terminal (input/print). Nos testes, `configurar_io` troca a
entrada e a saída por funções falsas; aí o texto sai inteiro (sem o efeito de
digitação) e `limpar` não mexe no terminal.
"""

import os
import sys

from core import utils

LARGURA = 45

_entrada = input
_saida = print
_terminal = True
_cores = True
_suporta_cores = True

RESET = "\033[0m"
ESTILOS = {
    "titulo": "\033[1;33m",
    "destaque": "\033[1m",
    "perigo": "\033[1;31m",
    "sucesso": "\033[32m",
    "aviso": "\033[33m",
    "magia": "\033[36m",
    "memoria": "\033[35m",
    "sutil": "\033[2m",
}


def configurar_io(entrada=None, saida=None):
    """Injeta funções de entrada/saída. Sem argumentos, volta ao terminal."""
    global _entrada, _saida, _terminal
    _terminal = entrada is None and saida is None
    _entrada = entrada or input
    _saida = saida or print


def preparar_terminal():
    """Liga as sequências ANSI no console do Windows; sem terminal de verdade, nada de cores."""
    global _suporta_cores
    if os.name == "nt":
        os.system("")
    _suporta_cores = sys.stdout.isatty()


def definir_cores(ligadas):
    global _cores
    _cores = bool(ligadas)


def cores_ligadas():
    """Preferência do jogador (menu de Opções)."""
    return _cores


def cor(texto, estilo):
    """Pinta o texto com um estilo de ESTILOS. Sem cores (opção, teste ou terminal), devolve o texto puro."""
    if not (_cores and _terminal and _suporta_cores) or estilo not in ESTILOS:
        return texto
    return f"{ESTILOS[estilo]}{texto}{RESET}"


def cor_vida(atual, maximo):
    """"atual/maximo" em verde, amarelo ou vermelho conforme a fração restante."""
    fracao = atual / maximo if maximo else 0
    estilo = "sucesso" if fracao > 0.5 else "aviso" if fracao > 0.25 else "perigo"
    return cor(f"{atual}/{maximo}", estilo)


def mostrar(texto=""):
    """Imprime o texto de uma vez."""
    _saida(texto)


def narrar(texto, velocidade=utils.VELOCIDADE_PADRAO):
    """Imprime o texto letra por letra (respeita a velocidade das Opções)."""
    if _terminal:
        utils.escrever_texto(texto, velocidade)
    else:
        _saida(texto)


def ler(prompt=""):
    """Lê uma linha digitada pelo jogador, sem espaços nas pontas."""
    return _entrada(prompt).strip()


def pausar(mensagem="(Pressione ENTER para continuar)"):
    _entrada(f"\n{mensagem}")


def limpar():
    if _terminal:
        os.system("cls" if os.name == "nt" else "clear")


def separador():
    _saida(cor("=" * LARGURA, "sutil"))


def cabecalho(titulo):
    separador()
    _saida(cor(titulo.center(LARGURA).rstrip(), "titulo"))
    separador()


def mostrar_arte(linhas, estilo=None):
    """Mostra uma arte ASCII (lista de linhas) centralizada como um bloco na LARGURA."""
    largura = max((len(linha) for linha in linhas), default=0)
    margem = " " * max(0, (LARGURA - largura) // 2)
    for linha in linhas:
        texto = (margem + linha).rstrip()
        _saida(cor(texto, estilo) if estilo else texto)


def escolher(titulo, opcoes, prompt="Escolha uma opção: ", msg_invalida="Opção inválida."):
    """
    Mostra as opções e repete a pergunta até o jogador digitar uma chave válida.

    `opcoes` é um dict {chave: rótulo} (ou lista de pares); devolve a chave.
    `titulo` pode ser None quando o cabeçalho já foi desenhado por quem chama.
    """
    opcoes = {str(chave): rotulo for chave, rotulo in dict(opcoes).items()}
    if titulo:
        cabecalho(titulo)
    for chave, rotulo in opcoes.items():
        _saida(f"{cor(chave, 'destaque')}. {rotulo}")
    separador()
    while True:
        escolha = ler(f"\n{prompt}")
        if escolha in opcoes:
            return escolha
        _saida(msg_invalida)


def g(heroi, masculino, feminino):
    """Escolhe a forma da palavra pelo gênero do protagonista: g(heroi, "o Arquiteto", "a Arquiteta")."""
    return feminino if getattr(heroi, "genero", "masculino") == "feminino" else masculino
