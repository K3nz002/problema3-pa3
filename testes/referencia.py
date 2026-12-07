"""Implementacao de referencia do contrato, SO para teste.

Fica fora do nucleo, entao usa dict, set, heapq e sorted a vontade: o
objetivo aqui e ser simples e obviamente correta, nao rapida nem permitida
no nucleo. Serve para gerar a resposta esperada de qualquer arquivo de
operacoes (inclusive as cargas, que vem sem respostas) e para conferir a
saida do programa linha a linha.

A ROTA aceita qualquer caminho de menor tempo, entao ela nao e comparada
como texto: confere-se o tempo e se o caminho e valido naquele momento
(comeca em a, termina em b, cada passo e um trecho nao alagado, e a soma
dos minutos bate com o tempo).
"""
import heapq


def ler_operacoes(caminho):
    with open(caminho, encoding="utf-8-sig", errors="replace") as arq:
        texto = arq.read()
    ops = []
    for linha in texto.splitlines():
        p = linha.split()
        if p and not p[0].startswith("#"):
            ops.append(p)
    return ops


class Referencia:
    def __init__(self):
        self.ubs = {}       # codigo -> bool
        self.viz = {}       # codigo -> {vizinho: aresta}
        # aresta = [minutos, alagado], o MESMO objeto nos dois sentidos

    # ---------- mapa ----------
    def ponto(self, cod, tipo=None):
        if cod in self.ubs:
            return "DUPLICADO"
        self.ubs[cod] = (tipo == "UBS")
        self.viz[cod] = {}
        return "OK"

    def trecho(self, a, b, minutos_txt):
        if a not in self.ubs or b not in self.ubs:
            return "NAOEXISTE"
        try:
            m = int(minutos_txt)
        except ValueError:
            m = 0
        if a == b or m <= 0:
            return "INVALIDO"
        if b in self.viz[a]:
            return "DUPLICADO"
        aresta = [m, False]
        self.viz[a][b] = aresta
        self.viz[b][a] = aresta
        return "OK"

    def mudar(self, a, b, alagar):
        if a not in self.viz or b not in self.viz[a]:
            return "NAOEXISTE"
        aresta = self.viz[a][b]
        if aresta[1] == alagar:
            return "JA"
        aresta[1] = alagar
        return "OK"

    def livres(self, u):
        for v, (m, alagado) in self.viz[u].items():
            if not alagado:
                yield v, m

    # ---------- consultas ----------
    def passos(self, a, b):
        if a not in self.ubs or b not in self.ubs:
            return "NAOEXISTE"
        dist = {a: 0}
        fila = [a]
        for u in fila:
            if u == b:
                return str(dist[u])
            for v, _ in self.livres(u):
                if v not in dist:
                    dist[v] = dist[u] + 1
                    fila.append(v)
        return "SEMCAMINHO"

    def dijkstra(self, a):
        dist = {a: 0}
        heap = [(0, a)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            for v, m in self.livres(u):
                if d + m < dist.get(v, float("inf")):
                    dist[v] = d + m
                    heapq.heappush(heap, (d + m, v))
        return dist

    def tempo(self, a, b):
        if a not in self.ubs or b not in self.ubs:
            return "NAOEXISTE"
        dist = self.dijkstra(a)
        return str(dist[b]) if b in dist else "SEMCAMINHO"

    def ubsprox(self, a):
        if a not in self.ubs:
            return "NAOEXISTE"
        dist = self.dijkstra(a)
        candidatas = [(d, c) for c, d in dist.items() if self.ubs[c]]
        if not candidatas:
            return "NENHUMA"
        d, c = min(candidatas)  # menor tempo; no empate, menor codigo
        return f"{c} {d}"

    def isolados(self):
        alcancado = set(c for c, e in self.ubs.items() if e)
        fila = list(alcancado)
        for u in fila:
            for v, _ in self.livres(u):
                if v not in alcancado:
                    alcancado.add(v)
                    fila.append(v)
        fora = sorted(c for c in self.ubs if c not in alcancado)
        return [str(len(fora))] + fora

    def criticos(self):
        # pontes (Tarjan iterativo) sobre os trechos nao alagados
        ordem, baixo, pontes = {}, {}, []
        contador = 0
        for raiz in self.ubs:
            if raiz in ordem:
                continue
            ordem[raiz] = baixo[raiz] = contador
            contador += 1
            pilha = [(raiz, None, iter(list(self.livres(raiz))))]
            while pilha:
                u, pai, it = pilha[-1]
                avancou = False
                for v, _ in it:
                    if v == pai:
                        continue
                    if v in ordem:
                        baixo[u] = min(baixo[u], ordem[v])
                    else:
                        ordem[v] = baixo[v] = contador
                        contador += 1
                        pilha.append((v, u, iter(list(self.livres(v)))))
                        avancou = True
                        break
                if not avancou:
                    pilha.pop()
                    if pai is not None:
                        baixo[pai] = min(baixo[pai], baixo[u])
                        if baixo[u] > ordem[pai]:
                            pontes.append(tuple(sorted((pai, u))))
        pontes.sort()
        return [str(len(pontes))] + [f"{a} {b}" for a, b in pontes]

    def rota_valida(self, linha, a, b, tempo_esperado):
        """Confere uma resposta de ROTA do programa. Devolve None se ok, ou o motivo."""
        p = linha.split()
        if not p or p[0] != tempo_esperado:
            return f"tempo errado (esperado {tempo_esperado})"
        caminho = p[1:]
        if not caminho or caminho[0] != a or caminho[-1] != b:
            return f"caminho deveria ir de {a} ate {b}"
        soma = 0
        for x, y in zip(caminho, caminho[1:]):
            aresta = self.viz.get(x, {}).get(y)
            if aresta is None:
                return f"nao existe trecho {x}-{y}"
            if aresta[1]:
                return f"trecho {x}-{y} esta alagado"
            soma += aresta[0]
        if str(soma) != tempo_esperado:
            return f"a soma dos trechos da {soma}, nao {tempo_esperado}"
        return None


def conferir(ops, linhas, limite_divergencias=5):
    """Simula as operacoes e confere as linhas de saida do programa.

    Devolve (quantidade de operacoes certas, lista de divergencias, linhas sobrando,
    erros por comando). Cada divergencia e (numero da operacao, operacao,
    esperado, obtido); depois do limite, entra None (so para contar).
    """
    ref = Referencia()
    pos = 0
    certas = 0
    divergencias = []
    erros_por_cmd = {}

    def pegar(n):
        nonlocal pos
        bloco = linhas[pos:pos + n]
        pos += n
        return bloco + ["<faltou linha>"] * (n - len(bloco))

    for num, p in enumerate(ops, 1):
        cmd = p[0].upper()
        n = len(p)
        texto_op = " ".join(p)
        esperado = None   # lista de linhas
        obtido = None
        problema = None

        if cmd == "PONTO" and n in (2, 3):
            esperado = [ref.ponto(p[1], p[2] if n == 3 else None)]
        elif cmd == "TRECHO" and n == 4:
            esperado = [ref.trecho(p[1], p[2], p[3])]
        elif cmd == "ALAGA" and n == 3:
            esperado = [ref.mudar(p[1], p[2], True)]
        elif cmd == "LIBERA" and n == 3:
            esperado = [ref.mudar(p[1], p[2], False)]
        elif cmd == "PASSOS" and n == 3:
            esperado = [ref.passos(p[1], p[2])]
        elif cmd == "TEMPO" and n == 3:
            esperado = [ref.tempo(p[1], p[2])]
        elif cmd == "UBSPROX" and n == 2:
            esperado = [ref.ubsprox(p[1])]
        elif cmd == "ROTA" and n == 3:
            t = ref.tempo(p[1], p[2])
            obtido = pegar(1)
            if t in ("NAOEXISTE", "SEMCAMINHO"):
                esperado = [t]
            else:
                motivo = ref.rota_valida(obtido[0], p[1], p[2], t)
                esperado = obtido if motivo is None else [f"{t} <caminho de {p[1]} ate {p[2]}>"]
                problema = motivo
        elif cmd in ("ISOLADOS", "CRITICOS") and n == 1:
            esperado = ref.isolados() if cmd == "ISOLADOS" else ref.criticos()
            obtido = pegar(1)
            try:
                k = int(obtido[0])
            except ValueError:
                k = 0
            obtido += pegar(max(k, 0))
        else:
            esperado = ["ERRO"]

        if obtido is None:
            obtido = pegar(len(esperado))

        if obtido == esperado and problema is None:
            certas += 1
            continue
        erros_por_cmd[cmd] = erros_por_cmd.get(cmd, 0) + 1
        if len(divergencias) < limite_divergencias:
            esp = " | ".join(esperado)
            if problema:
                esp += f"  ({problema})"
            divergencias.append((num, texto_op, esp, " | ".join(obtido)))
        else:
            divergencias.append(None)  # so conta

    sobrando = len(linhas) - pos
    return certas, divergencias, sobrando, erros_por_cmd


def gerar_saida(ops):
    """Saida esperada completa (para ROTA, um caminho qualquer de menor tempo)."""
    ref = Referencia()
    saida = []
    for p in ops:
        cmd, n = p[0].upper(), len(p)
        if cmd == "ROTA" and n == 3:
            t = ref.tempo(p[1], p[2])
            if t in ("NAOEXISTE", "SEMCAMINHO"):
                saida.append(t)
                continue
            # reconstroi um caminho com Dijkstra guardando o anterior
            dist, ant, heap = {p[1]: 0}, {}, [(0, p[1])]
            while heap:
                d, u = heapq.heappop(heap)
                if d > dist[u]:
                    continue
                for v, m in ref.livres(u):
                    if d + m < dist.get(v, float("inf")):
                        dist[v], ant[v] = d + m, u
                        heapq.heappush(heap, (d + m, v))
            caminho = [p[2]]
            while caminho[-1] != p[1]:
                caminho.append(ant[caminho[-1]])
            saida.append(t + " " + " ".join(reversed(caminho)))
            continue
        linhas_op = {
            "PONTO": lambda: [ref.ponto(p[1], p[2] if n == 3 else None)] if n in (2, 3) else None,
            "TRECHO": lambda: [ref.trecho(p[1], p[2], p[3])] if n == 4 else None,
            "ALAGA": lambda: [ref.mudar(p[1], p[2], True)] if n == 3 else None,
            "LIBERA": lambda: [ref.mudar(p[1], p[2], False)] if n == 3 else None,
            "PASSOS": lambda: [ref.passos(p[1], p[2])] if n == 3 else None,
            "TEMPO": lambda: [ref.tempo(p[1], p[2])] if n == 3 else None,
            "UBSPROX": lambda: [ref.ubsprox(p[1])] if n == 2 else None,
            "ISOLADOS": lambda: ref.isolados() if n == 1 else None,
            "CRITICOS": lambda: ref.criticos() if n == 1 else None,
        }.get(cmd, lambda: None)()
        saida.extend(linhas_op if linhas_op is not None else ["ERRO"])
    return saida
