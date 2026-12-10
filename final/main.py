import sys
import time

from grafo import Grafo
from ponto import ponto
from trecho import trecho
from libera import mudar_alagado
from passos import passos
from tempo import tempo
from rota import rota
from ubsprox import ubsprox
from isolados import isolados


def ler_operacoes(caminho):
    # le o arquivo inteiro antes de executar (regra do contrato)
    # utf-8-sig tira o BOM que alguns editores do Windows colocam no inicio
    with open(caminho, encoding="utf-8-sig", errors="replace") as arq:
        texto = arq.read()

    operacoes = []
    for linha in texto.splitlines():
        partes = linha.split()  # split sem argumento aceita espacos, tabs e \r
        if len(partes) == 0:
            continue  # linha em branco
        if partes[0].startswith("#"):
            continue  # comentario
        operacoes.append(partes)
    return operacoes


def para_inteiro(texto):
    try:
        return int(texto)
    except ValueError:
        return 0  # minutos invalidos viram 0, e o TRECHO responde INVALIDO


def executar(grafo, p):
    cmd = p[0].upper()
    n = len(p)

    if cmd == "PONTO" and n in (2, 3):
        return ponto(grafo, p[1], p[2] if n == 3 else None)
    if cmd == "TRECHO" and n == 4:
        return trecho(grafo, p[1], p[2], para_inteiro(p[3]))
    if cmd == "ALAGA" and n == 3:
        return mudar_alagado(grafo, p[1], p[2], True)
    if cmd == "LIBERA" and n == 3:
        return mudar_alagado(grafo, p[1], p[2], False)
    if cmd == "PASSOS" and n == 3:
        return passos(grafo, p[1], p[2])
    if cmd == "TEMPO" and n == 3:
        return tempo(grafo, p[1], p[2])
    if cmd == "ROTA" and n == 3:
        return rota(grafo, p[1], p[2])
    if cmd == "UBSPROX" and n == 2:
        return ubsprox(grafo, p[1])
    if cmd == "ISOLADOS" and n == 1:
        return isolados(grafo)
    return "ERRO"  # comando desconhecido ou com numero errado de argumentos


def main():
    if len(sys.argv) < 2:
        sys.stderr.write("uso: python main.py <arquivo de operacoes>\n")
        sys.exit(1)

    operacoes = ler_operacoes(sys.argv[1])
    grafo = Grafo()
    respostas = []

    # mede so o tempo das operacoes (a leitura do arquivo fica de fora)
    inicio = time.perf_counter()
    for p in operacoes:
        try:
            respostas.append(str(executar(grafo, p)))
        except Exception:
            # uma operacao com erro nao derruba o programa inteiro
            respostas.append("ERRO")
    fim = time.perf_counter()

    # escreve todas as respostas de uma vez, no final
    if respostas:
        sys.stdout.write("\n".join(respostas) + "\n")
    sys.stdout.flush()
    sys.stderr.write(f"TEMPO_MS {(fim - inicio) * 1000:.3f}\n")


if __name__ == "__main__":
    main()
