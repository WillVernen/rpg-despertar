import sys
import time

VELOCIDADE_PADRAO = 0.03

# Segundos por letra. 0 = texto instantâneo. Alterado pelo menu de Opções.
VELOCIDADE_TEXTO = VELOCIDADE_PADRAO

OPCOES_VELOCIDADE = {
    "1": ("Lenta", 0.05),
    "2": ("Normal", VELOCIDADE_PADRAO),
    "3": ("Rápida", 0.01),
    "4": ("Instantânea", 0),
}


def definir_velocidade_texto(velocidade):
    global VELOCIDADE_TEXTO
    VELOCIDADE_TEXTO = max(0, velocidade)


def escrever_texto(texto, velocidade=VELOCIDADE_PADRAO):
    """
    Imprime o texto letra por letra no terminal para criar imersão narrativa.

    `velocidade` é relativa ao padrão (0.03): um texto escrito com 0.06 fica
    duas vezes mais lento que o normal, na proporção da VELOCIDADE_TEXTO atual.
    """
    atraso = VELOCIDADE_TEXTO * (velocidade / VELOCIDADE_PADRAO)
    if atraso <= 0:
        print(texto)
        return

    for letra in texto:
        sys.stdout.write(letra)
        sys.stdout.flush()  # Força o terminal a exibir a letra imediatamente
        time.sleep(atraso)
    print()  # Garante a quebra de linha no final da frase
