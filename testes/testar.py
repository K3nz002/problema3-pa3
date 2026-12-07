"""Tester do Problema 3: roda o programa pelo executar.txt e confere as respostas.

Uso (a partir da raiz do repositorio):
    python testes/testar.py                    pequeno.txt, variantes Windows e casos de borda
    python testes/testar.py --cargas           tambem as 4 cargas (conferidas pela referencia)
    python testes/testar.py --cargas 1000 5000 so as cargas escolhidas
    python testes/testar.py --versao final     so uma versao (alternativa ou final)
    python testes/testar.py arq1.txt arq2.txt  arquivos especificos (ex.: o da apresentacao)
    python testes/testar.py --limite 60        limite de tempo por execucao, em segundos

Para cada execucao confere:
  1. o programa terminou dentro do limite e saiu com codigo 0;
  2. a saida de erro tem exatamente uma linha TEMPO_MS com tres casas decimais;
  3. cada resposta bate com a implementacao de referencia (testes/referencia.py).
     A ROTA aceita qualquer caminho de menor tempo: confere-se o tempo e se o
     caminho e valido naquele momento.

Antes de tudo, a propria referencia e conferida contra os gabaritos da
professora (pequeno_esperado.txt e pequeno_criticos_esperado.txt).
"""
import argparse
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import MATERIAL, PADRAO_TEMPO, RAIZ, VERSOES, rodar  # noqa: E402
from referencia import conferir, ler_operacoes  # noqa: E402

PASTA_TESTES = os.path.dirname(os.path.abspath(__file__))


def ler_linhas(caminho):
    with open(caminho, encoding="utf-8-sig") as arq:
        return arq.read().splitlines()


def autoteste_referencia():
    """A referencia so serve de gabarito se ela mesma acertar os gabaritos oficiais."""
    ok = True
    pares = [
        ("pequeno.txt", "pequeno_esperado.txt"),
        ("pequeno_criticos.txt", "pequeno_criticos_esperado.txt"),
        (os.path.join(PASTA_TESTES, "casos_borda.txt"), os.path.join(PASTA_TESTES, "casos_borda_esperado.txt")),
    ]
    for entrada, esperado in pares:
        entrada = os.path.join(MATERIAL, entrada)
        esperado = os.path.join(MATERIAL, esperado)
        ops = ler_operacoes(entrada)
        certas, div, sobrando, _ = conferir(ops, ler_linhas(esperado))
        nome = os.path.basename(entrada)
        if div or sobrando:
            ok = False
            print(f"  [FALHOU] referencia x gabarito de {nome}: {len(div)} divergencias")
            for d in div:
                if d:
                    print(f"           op {d[0]} {d[1]!r}: gabarito {d[3]!r}, referencia {d[2]!r}")
        else:
            print(f"  [ok] referencia acerta {certas}/{len(ops)} operacoes de {nome}")
    return ok


def variante_windows(origem):
    """Copia do arquivo com BOM, \\r\\n, tabs e espacos sobrando: o programa deve dar o mesmo resultado."""
    with open(origem, encoding="utf-8") as arq:
        linhas = arq.read().splitlines()
    novas = []
    for i, l in enumerate(linhas):
        if i % 3 == 0:
            l = l.replace(" ", "\t")
        if i % 4 == 1:
            l = "  " + l + "   "
        novas.append(l)
    fd, caminho = tempfile.mkstemp(prefix="p3_windows_", suffix=".txt")
    with os.fdopen(fd, "w", encoding="utf-8-sig", newline="\r\n") as arq:
        arq.write("\n".join(novas) + "\n")
    return caminho


def testar_arquivo(versao, caminho, limite, nome=None):
    nome = nome or os.path.basename(caminho)
    rotulo = f"{versao:11} {nome:28}"
    print(f"  ... rodando {rotulo} (limite {limite} s)", flush=True)
    r = rodar(versao, caminho, limite)

    if not r["terminou"]:
        print(f"  [NAO_TERMINOU] {rotulo} passou de {limite} s")
        return False

    problemas = []
    if r["codigo_saida"] != 0:
        problemas.append(f"saiu com codigo {r['codigo_saida']}")
    linhas_erro = [l for l in r["erro"].splitlines() if l.strip()]
    tempos = [l for l in linhas_erro if PADRAO_TEMPO.match(l.strip())]
    if len(tempos) != 1:
        problemas.append(f"esperava 1 linha 'TEMPO_MS x.xxx' na saida de erro, achou {len(tempos)}")
    outras = [l for l in linhas_erro if not PADRAO_TEMPO.match(l.strip())]
    if outras:
        problemas.append("saida de erro tem mais coisa: " + " / ".join(outras[-3:]))

    ops = ler_operacoes(caminho)
    certas, div, sobrando, por_cmd = conferir(ops, r["saida"])
    if sobrando > 0:
        problemas.append(f"{sobrando} linhas de saida a mais no final")

    tempo = f"{r['tempo_ms']:.0f} ms" if r["tempo_ms"] is not None else "sem TEMPO_MS"
    if not div and not problemas:
        print(f"  [ok] {rotulo} {certas}/{len(ops)} operacoes certas, {tempo}")
        return True

    print(f"  [FALHOU] {rotulo} {certas}/{len(ops)} operacoes certas, {tempo}")
    for p in problemas:
        print(f"           - {p}")
    if por_cmd:
        resumo = ", ".join(f"{c} {n}" for c, n in sorted(por_cmd.items(), key=lambda x: -x[1]))
        print(f"           erradas por comando: {resumo}")
    mostradas = [d for d in div if d]
    for num, op, esp, obt in mostradas:
        print(f"           op {num} {op!r}")
        print(f"              esperado: {esp}")
        print(f"              obtido:   {obt}")
    if len(div) > len(mostradas):
        print(f"           ... e mais {len(div) - len(mostradas)} divergencias")
    return False


def main():
    ap = argparse.ArgumentParser(description="Tester do Problema 3")
    ap.add_argument("arquivos", nargs="*", help="arquivos de operacoes especificos")
    ap.add_argument("--versao", choices=list(VERSOES), help="testa so uma versao")
    ap.add_argument("--cargas", nargs="*", metavar="TAMANHO",
                    help="inclui as cargas; sem numero roda as 4, com numero so as escolhidas (ex.: --cargas 1000 5000)")
    ap.add_argument("--limite", type=int, default=300, help="limite por execucao (s), padrao 300")
    args = ap.parse_args()

    versoes = [args.versao] if args.versao else list(VERSOES)
    print("== 1. a referencia confere com os gabaritos oficiais?")
    if not autoteste_referencia():
        print("A referencia esta errada; corrija testes/referencia.py antes de confiar no resto.")
        sys.exit(2)

    temporarios = []
    if args.arquivos:
        alvos = [(os.path.abspath(a), None) for a in args.arquivos]
    else:
        pequeno = os.path.join(MATERIAL, "pequeno.txt")
        win = variante_windows(pequeno)
        temporarios.append(win)
        alvos = [
            (pequeno, None),
            (win, "pequeno (BOM, CRLF, tabs)"),
            (os.path.join(PASTA_TESTES, "casos_borda.txt"), None),
        ]
        if args.cargas is not None:
            pasta = os.path.join(MATERIAL, "cargas")
            for f in sorted(os.listdir(pasta)):
                tamanho = f.replace("carga_", "").replace(".txt", "").lstrip("0")
                if not args.cargas or tamanho in args.cargas:
                    alvos.append((os.path.join(pasta, f), None))

    print(f"\n== 2. programa pelo executar.txt (raiz: {RAIZ})")
    tudo_ok = True
    for versao in versoes:
        for caminho, nome in alvos:
            tudo_ok &= testar_arquivo(versao, caminho, args.limite, nome)

    for t in temporarios:
        os.remove(t)
    print("\nRESULTADO:", "tudo certo" if tudo_ok else "ha falhas (veja acima)")
    sys.exit(0 if tudo_ok else 1)


if __name__ == "__main__":
    main()
