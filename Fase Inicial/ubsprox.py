from grafo import *


def ubsprox(grafo, a):
    if not grafo.existe_ponto(a):
        return "NAOEXISTE"

    origem = grafo.pontos.index(a)
    if grafo.ubs[origem]:
        return f"{a} 0"

    n = len(grafo.pontos)
    INF = float("inf")
    dist = [INF] * n
    fechado = [False] * n
    dist[origem] = 0

    melhor_cod = None
    melhor_dist = INF

    # Dijkstra sem heap: a cada passo varre o vetor inteiro atras do menor
    while True:
        u = -1
        menor = INF
        for i in range(n):
            if not fechado[i] and dist[i] < menor:
                menor = dist[i]
                u = i

        if u == -1:
            break  # nao sobrou ninguem alcancavel
        if menor > melhor_dist:
            break  # daqui pra frente so tem tempo maior; nenhuma UBS empata

        fechado[u] = True

        if grafo.ubs[u]:
            cod = grafo.pontos[u]
            if menor < melhor_dist or cod < melhor_cod:
                melhor_dist = menor
                melhor_cod = cod
            continue  # nao precisa expandir a partir de uma UBS

        for v, minutos, alagado in grafo.arestas[u]:
            if alagado or fechado[v]:
                continue
            nova = menor + minutos
            if nova < dist[v]:
                dist[v] = nova

    if melhor_cod is None:
        return "NENHUMA"
    return f"{melhor_cod} {melhor_dist}"