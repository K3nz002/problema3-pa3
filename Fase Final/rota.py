from grafo import *


def heap_push(fila, item):
    fila.append(item)
    i = len(fila) - 1
    while i > 0:
        pai = (i - 1) // 2
        if fila[i][0] < fila[pai][0]:
            fila[i], fila[pai] = fila[pai], fila[i]
            i = pai
        else:
            break


def heap_pop(fila):
    if len(fila) == 1:
        return fila.pop()
    topo = fila[0]
    fila[0] = fila.pop()
    n = len(fila)
    i = 0
    while True:
        menor = i
        esq = 2 * i + 1
        dir = 2 * i + 2
        if esq < n and fila[esq][0] < fila[menor][0]:
            menor = esq
        if dir < n and fila[dir][0] < fila[menor][0]:
            menor = dir
        if menor != i:
            fila[i], fila[menor] = fila[menor], fila[i]
            i = menor
        else:
            break
    return topo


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
        custo, u = heap_pop(fila)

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
                heap_push(fila, (nova, v))

    if dist[destino] == INF:
        return "SEMCAMINHO"

    caminho = []
    atual = destino
    while atual != -1:
        caminho.append(grafo.pontos[atual])
        atual = anterior[atual]

    caminho.reverse()
    return f"{dist[destino]} {' '.join(caminho)}"
