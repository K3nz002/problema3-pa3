"""Mede as cargas pelo executar.txt e mostra o resultado no terminal.

Uso (a partir da raiz do repositorio):
    python medicoes/medir.py                      4 cargas x 2 versoes x 3 execucoes, so no terminal
    python medicoes/medir.py --versao inicial     so uma versao (inicial ou final)
    python medicoes/medir.py --carga 1000         so uma carga (1000, 5000, 20000 ou 50000)
    python medicoes/medir.py --salvar             tambem grava no medicoes/medicoes.csv (entregavel)
    python medicoes/medir.py --execucoes 1        menos execucoes (teste rapido)

Sem --salvar nada e gravado: da para testar a vontade. Com --salvar, rodadas
separadas se completam: cada rodada so substitui as linhas da carga e da
versao que ela mede, e mantem o resto do medicoes.csv.

Formato exigido pelo enunciado, separado por ponto e virgula:
    arquivo;versao;execucao;tempo_ms;memoria_mb
A versao "inicial" (Fase Inicial, linha 2 do executar.txt) e gravada no csv
como "alternativa", porque o enunciado exige os nomes alternativa e final.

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
from comum import MATERIAL, NOME_NO_CSV, RAIZ, VERSOES, rodar  # noqa: E402

# o csv usa "alternativa" (exigencia do enunciado); o terminal mostra "inicial"
NOME_NO_TERMINAL = {csv: nome for nome, csv in NOME_NO_CSV.items()}

SAIDA = os.path.join(RAIZ, "medicoes", "medicoes.csv")


def main():
    ap = argparse.ArgumentParser(description="Medicoes do Problema 3")
    ap.add_argument("--versao", choices=list(VERSOES), help="mede so uma versao")
    ap.add_argument("--carga", metavar="TAMANHO",
                    help="mede so uma carga (1000, 5000, 20000 ou 50000); sem esta opcao, as 4")
    ap.add_argument("--salvar", action="store_true",
                    help="grava o resultado no medicoes.csv (entregavel); sem esta opcao, so mostra no terminal")
    ap.add_argument("--execucoes", type=int, default=3, help="execucoes por arquivo (padrao 3)")
    ap.add_argument("--limite", type=int, default=300, help="limite por execucao em segundos (padrao 300)")
    ap.add_argument("--saida", default=SAIDA, help="arquivo csv de saida")
    ap.add_argument("--pular-apos-estouro", action="store_true",
                    help="depois de um NAO_TERMINOU, nao roda as outras execucoes daquele arquivo "
                         "(economiza tempo em testes; para o csv oficial, rode sem esta opcao)")
    args = ap.parse_args()

    versoes = [args.versao] if args.versao else list(VERSOES)
    pasta = os.path.join(MATERIAL, "cargas")
    cargas = []
    for f in sorted(os.listdir(pasta)):
        tamanho = f.replace("carga_", "").replace(".txt", "").lstrip("0")
        if f.endswith(".txt") and (not args.carga or tamanho == args.carga.replace(".", "").lstrip("0")):
            cargas.append(f)
    if not cargas:
        raise SystemExit(f"carga {args.carga} nao existe; use 1000, 5000, 20000 ou 50000")

    # so substitui as linhas que esta rodada mede (mesma carga e mesma versao);
    # o resto do csv (outras cargas ou a outra versao) e mantido
    anteriores = []
    if os.path.exists(args.saida):
        with open(args.saida, encoding="utf-8") as arq:
            for linha in arq.read().splitlines()[1:]:
                campos = linha.split(";")
                medidas_agora = [NOME_NO_CSV[v] for v in versoes]
                if len(campos) == 5 and not (campos[0] in cargas and campos[1] in medidas_agora):
                    anteriores.append(linha)
        if anteriores:
            print(f"mantendo {len(anteriores)} linhas ja medidas antes (outras cargas ou versao)")

    linhas = ["arquivo;versao;execucao;tempo_ms;memoria_mb"]
    novas = []
    for arquivo in cargas:
        for versao in versoes:
            estourou = False
            for execucao in range(1, args.execucoes + 1):
                if estourou and args.pular_apos_estouro:
                    tempo, memoria = "NAO_TERMINOU", "NAO_TERMINOU"
                else:
                    print(f"  rodando {arquivo} {versao} execucao {execucao} ...", end=" ", flush=True)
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
                linha = f"{arquivo};{NOME_NO_CSV[versao]};{execucao};{tempo};{memoria}"
                novas.append(linha)
                if tempo == "NAO_TERMINOU" and estourou and args.pular_apos_estouro and execucao > 1:
                    print(f"  {arquivo} {versao} execucao {execucao}: NAO_TERMINOU (pulada)")
                elif tempo in ("NAO_TERMINOU", "ERRO"):
                    print(tempo, flush=True)
                else:
                    print(f"{tempo} ms, {memoria} MB", flush=True)

    mostrar_tabela(novas)

    if not args.salvar:
        print("\n(so no terminal; para gravar no medicoes.csv, rode de novo com --salvar)")
        return

    # ordena por arquivo e versao (alternativa antes de final), mantendo a ordem das execucoes
    ordem_versao = {NOME_NO_CSV[v]: i for i, v in enumerate(VERSOES)}
    todas = anteriores + novas
    todas.sort(key=lambda l: (l.split(";")[0], ordem_versao.get(l.split(";")[1], 9), int(l.split(";")[2])))
    linhas += todas

    with open(args.saida, "w", encoding="utf-8", newline="\n") as arq:
        arq.write("\n".join(linhas) + "\n")
    print(f"\ngravado em {os.path.relpath(args.saida, RAIZ)} (entregavel do enunciado)")


def mediana(valores, casas=3):
    """Mediana das execucoes; se alguma nao terminou (ou deu erro), a mediana e esse texto."""
    for texto in ("NAO_TERMINOU", "ERRO"):
        if texto in valores:
            return texto
    numeros = sorted(float(v) for v in valores)  # codigo de teste: sorted e permitido aqui
    meio = len(numeros) // 2
    if len(numeros) % 2 == 1:
        return f"{numeros[meio]:.{casas}f}"
    return f"{(numeros[meio - 1] + numeros[meio]) / 2:.{casas}f}"


def mostrar_tabela(linhas_csv):
    """Tabela legivel no terminal: as execucoes de cada carga e versao, e a mediana."""
    grupos = {}
    for linha in linhas_csv:
        arquivo, versao, _, tempo, memoria = linha.split(";")
        versao = NOME_NO_TERMINAL.get(versao, versao)
        grupos.setdefault((arquivo, versao), []).append((tempo, memoria))

    n = max(len(v) for v in grupos.values())
    cab = ["carga", "versao"] + [f"exec {i} (ms)" for i in range(1, n + 1)] + ["mediana (ms)", "memoria med. (MB)"]
    tabela = [cab]
    for (arquivo, versao), execs in grupos.items():
        tempos = [t for t, _ in execs]
        memorias = [m for _, m in execs]
        tabela.append([arquivo.replace(".txt", ""), versao] + tempos + [""] * (n - len(tempos))
                      + [mediana(tempos), mediana(memorias, casas=1)])

    larguras = [max(len(str(l[i])) for l in tabela) for i in range(len(cab))]
    print()
    for i, l in enumerate(tabela):
        print("  " + " | ".join(str(c).ljust(larguras[j]) for j, c in enumerate(l)))
        if i == 0:
            print("  " + "-+-".join("-" * w for w in larguras))


if __name__ == "__main__":
    main()
