"""Gera medicoes/medicoes.csv rodando as cargas pelo executar.txt.

Uso (a partir da raiz do repositorio):
    python medicoes/medir.py                      4 cargas x 2 versoes x 3 execucoes
    python medicoes/medir.py --versao final       so uma versao
    python medicoes/medir.py --execucoes 1        menos execucoes (teste rapido)

Formato exigido pelo enunciado, separado por ponto e virgula:
    arquivo;versao;execucao;tempo_ms;memoria_mb

Metodo de medicao (o mesmo para as duas versoes):
  - tempo_ms: o valor que o proprio programa escreve em TEMPO_MS na saida de
    erro, ou seja, so o tempo das operacoes (sem ler o arquivo nem iniciar o Python);
  - memoria_mb: pico de memoria do processo (PeakWorkingSetSize no Windows,
    lido com GetProcessMemoryInfo ao final da execucao), em MB. Inclui o
    interpretador Python, que e igual nas duas versoes.
  - limite de 5 minutos por execucao; quem passa disso fica NAO_TERMINOU
    em tempo_ms e memoria_mb.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "testes"))
from comum import MATERIAL, RAIZ, VERSOES, rodar  # noqa: E402

SAIDA = os.path.join(RAIZ, "medicoes", "medicoes.csv")


def main():
    ap = argparse.ArgumentParser(description="Medicoes do Problema 3")
    ap.add_argument("--versao", choices=list(VERSOES), help="mede so uma versao")
    ap.add_argument("--execucoes", type=int, default=3, help="execucoes por arquivo (padrao 3)")
    ap.add_argument("--limite", type=int, default=300, help="limite por execucao em segundos (padrao 300)")
    ap.add_argument("--saida", default=SAIDA, help="arquivo csv de saida")
    ap.add_argument("--pular-apos-estouro", action="store_true",
                    help="depois de um NAO_TERMINOU, nao roda as outras execucoes daquele arquivo "
                         "(economiza tempo em testes; para o csv oficial, rode sem esta opcao)")
    args = ap.parse_args()

    versoes = [args.versao] if args.versao else list(VERSOES)
    pasta = os.path.join(MATERIAL, "cargas")
    cargas = sorted(f for f in os.listdir(pasta) if f.endswith(".txt"))

    # medir uma versao so nao apaga as linhas ja medidas da outra versao
    anteriores = []
    if os.path.exists(args.saida):
        with open(args.saida, encoding="utf-8") as arq:
            for linha in arq.read().splitlines()[1:]:
                campos = linha.split(";")
                if len(campos) == 5 and campos[1] not in versoes:
                    anteriores.append(linha)
        if anteriores:
            print(f"mantendo {len(anteriores)} linhas ja medidas de outra versao")

    linhas = ["arquivo;versao;execucao;tempo_ms;memoria_mb"]
    novas = []
    for arquivo in cargas:
        for versao in versoes:
            estourou = False
            for execucao in range(1, args.execucoes + 1):
                if estourou and args.pular_apos_estouro:
                    tempo, memoria = "NAO_TERMINOU", "NAO_TERMINOU"
                else:
                    print(f"  ... rodando {arquivo} {versao} execucao {execucao}", flush=True)
                    r = rodar(versao, os.path.join(pasta, arquivo), args.limite)
                    if not r["terminou"]:
                        estourou = True
                        tempo, memoria = "NAO_TERMINOU", "NAO_TERMINOU"
                    elif r["codigo_saida"] != 0 or r["tempo_ms"] is None:
                        tempo, memoria = "ERRO", "ERRO"
                        print(f"  aviso: {arquivo} {versao} falhou: {r['erro'].strip()[-200:]}")
                    else:
                        tempo = f"{r['tempo_ms']:.3f}"
                        memoria = f"{r['memoria_mb']:.1f}" if r["memoria_mb"] is not None else "ERRO"
                linha = f"{arquivo};{versao};{execucao};{tempo};{memoria}"
                novas.append(linha)
                print(linha, flush=True)

    # ordena por arquivo e versao (alternativa antes de final), mantendo a ordem das execucoes
    ordem_versao = {v: i for i, v in enumerate(VERSOES)}
    todas = anteriores + novas
    todas.sort(key=lambda l: (l.split(";")[0], ordem_versao.get(l.split(";")[1], 9), int(l.split(";")[2])))
    linhas += todas

    with open(args.saida, "w", encoding="utf-8", newline="\n") as arq:
        arq.write("\n".join(linhas) + "\n")
    print(f"\nsalvo em {os.path.relpath(args.saida, RAIZ)}")


if __name__ == "__main__":
    main()
