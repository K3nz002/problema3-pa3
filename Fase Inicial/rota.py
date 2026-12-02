import heapq
from grafo import *


def rota(grafo, a, b):
    if not grafo.existe_ponto(a) or not grafo.existe_ponto(b):
        return "NAOEXISTE"

    origem = grafo.pontos.index(a)
    destino = grafo.pontos.index(b)

    n = len(grafo.pontos)
    INF = float("inf")
    dist = [INF] * n
    anterior = [-1] * n
    dist[origem] = 0

    fila = [(0, origem)]

    while fila:
        custo, u = heapq.heappop(fila)

        if custo > dist[u]:
            continue

        if u == destino:
            break

        for v, minutos, alagado in grafo.arestas[u]:
            if alagado:
                continue
            nova = custo + minutos
            if nova < dist[v]:
                dist[v] = nova
                anterior[v] = u
                heapq.heappush(fila, (nova, v))

    if dist[destino] == INF:
        return "SEMROTA"

    caminho = []
    atual = destino
    while atual != -1:
        caminho.append(grafo.pontos[atual])
        atual = anterior[atual]

    caminho.reverse()
    return " -> ".join(caminho)
