import heapq
from grafo import *


def tempo(grafo, a, b):
    if not grafo.existe_ponto(a) or not grafo.existe_ponto(b):
        return "NAOEXISTE"

    origem = grafo.pontos.index(a)
    destino = grafo.pontos.index(b)

    n = len(grafo.pontos)
    INF = float("inf")
    dist = [INF] * n
    dist[origem] = 0

    fila = [(0, origem)]

    while fila:
        custo, u = heapq.heappop(fila)

        if custo > dist[u]:
            continue

        if u == destino:
            return str(custo)

        for v, minutos, alagado in grafo.arestas[u]:
            if alagado:
                continue
            nova = custo + minutos
            if nova < dist[v]:
                dist[v] = nova
                heapq.heappush(fila, (nova, v))

    return "SEMROTA"
