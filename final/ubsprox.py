from grafo import *
from tempo import heap_push, heap_pop  # heap minimo do Hitallo, reaproveitado


def ubsprox(grafo, a):
    # hash do grafo: acha o indice do ponto em O(1) em media, sem varrer a lista
    origem = grafo.indice_pontos.obter(a)
    if origem is None:
        return "NAOEXISTE"

    if grafo.ubs[origem]:
        return f"{a} 0"

    n = len(grafo.pontos)
    INF = float("inf")
    dist = [INF] * n
    dist[origem] = 0

    melhor_cod = None
    melhor_dist = INF

    # Dijkstra com heap: o menor tempo sai do heap em O(log V),
    # em vez de varrer o vetor inteiro a cada passo (versao inicial, O(V^2))
    heap = [(0, origem)]
    while heap:
        d, u = heap_pop(heap)

        if d > dist[u]:
            continue  # entrada velha: u ja saiu do heap com um tempo menor

        if d > melhor_dist:
            break  # daqui pra frente so tem tempo maior; nenhuma UBS empata

        if grafo.ubs[u]:
            cod = grafo.pontos[u]
            if d < melhor_dist or cod < melhor_cod:
                melhor_dist = d
                melhor_cod = cod
            continue  # nao precisa expandir a partir de uma UBS

        for v, minutos, alagado in grafo.arestas[u]:
            if alagado:
                continue
            nova = d + minutos
            if nova < dist[v]:
                dist[v] = nova
                heap_push(heap, (nova, v))

    if melhor_cod is None:
        return "NENHUMA"
    return f"{melhor_cod} {melhor_dist}"
