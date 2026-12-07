"""
Entrada e saída do jogo em um só lugar.

Por padrão usa o terminal (input/print). Nos testes, `configurar_io` troca a
entrada e a saída por funções falsas; aí o texto sai inteiro (sem o efeito de
digitação) e `limpar` não mexe no terminal.
"""

import os

from core import utils

LARGURA = 45

_entrada = input
_saida = print
_terminal = True


def configurar_io(entrada=None, saida=None):
    """Injeta funções de entrada/saída. Sem argumentos, volta ao terminal."""
    global _entrada, _saida, _terminal
    _terminal = entrada is None and saida is None
    _entrada = entrada or input
    _saida = saida or print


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
    _saida("=" * LARGURA)


def cabecalho(titulo):
    separador()
    _saida(titulo.center(LARGURA).rstrip())
    separador()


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
        _saida(f"{chave}. {rotulo}")
    separador()
    while True:
        escolha = ler(f"\n{prompt}")
        if escolha in opcoes:
            return escolha
        _saida(msg_invalida)


def g(heroi, masculino, feminino):
    """Escolhe a forma da palavra pelo gênero do protagonista: g(heroi, "o Arquiteto", "a Arquiteta")."""
    return feminino if getattr(heroi, "genero", "masculino") == "feminino" else masculino
