"""Gera o executável do jogo com PyInstaller e o pacote .zip para a release.

Uso: python tools/build_exe.py [--versao 0.1.0]

Saída em `dist/`: `ODespertar.exe` e `ODespertar-<versao>-windows.zip` (exe + LEIAME).
Requer PyInstaller (`pip install -r requirements-dev.txt`).
"""

import argparse
import os
import shutil
import sys
import zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOME = "ODespertar"
DIST = os.path.join(RAIZ, "dist")
BUILD = os.path.join(RAIZ, "build")

LEIAME = """O Despertar — RPG de texto
===========================

Como jogar: dê dois cliques em ODespertar.exe. O jogo abre numa janela de terminal.

- Os saves (savegame*.json) e as opções (opcoes.json) ficam na mesma pasta do .exe.
  Para continuar a partida em outra versão, copie esses arquivos junto.
- Se as cores aparecerem como códigos estranhos, desligue-as em Opções no menu.
- O Windows pode avisar que o app não é reconhecido (o .exe não é assinado):
  clique em "Mais informações" > "Executar assim mesmo".

Versão {versao}
"""


def gerar_exe():
    import PyInstaller.__main__

    PyInstaller.__main__.run([
        os.path.join(RAIZ, "main.py"),
        "--onefile",
        "--console",
        "--clean",
        "--noconfirm",
        "--name", NOME,
        "--distpath", DIST,
        "--workpath", BUILD,
        "--specpath", BUILD,
        "--paths", RAIZ,
    ])
    return os.path.join(DIST, f"{NOME}.exe")


def empacotar(exe, versao):
    caminho = os.path.join(DIST, f"{NOME}-{versao}-windows.zip")
    with zipfile.ZipFile(caminho, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(exe, f"{NOME}/{NOME}.exe")
        z.writestr(f"{NOME}/LEIAME.txt", LEIAME.format(versao=versao))
        z.write(os.path.join(RAIZ, "LICENSE"), f"{NOME}/LICENSE.txt")
    return caminho


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--versao", default="0.1.0", help="versão no nome do .zip (padrão: 0.1.0)")
    args = parser.parse_args()

    if sys.platform != "win32":
        print("Aviso: o PyInstaller gera executável só para o sistema em que roda.")
    shutil.rmtree(DIST, ignore_errors=True)
    exe = gerar_exe()
    pacote = empacotar(exe, args.versao)
    print(f"\nExecutável: {exe}\nPacote:     {pacote}")


if __name__ == "__main__":
    main()
