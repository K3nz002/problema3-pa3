from grafo import *

def passos(grafo, a, b):
    if not grafo.existe_ponto(a) or not grafo.existe_ponto(b):
        return "NAOEXISTE"
    origem = grafo.pontos.index(a)
    destino = grafo.pontos.index(b)
    dist = [-1] * len(grafo.pontos)
    dist[origem] = 0
    fila = [origem]
    inicio = 0
    while inicio < len(fila):
        u = fila[inicio]; inicio += 1
        if u == destino:
            return str(dist[u])
        for v, _, alagado in grafo.arestas[u]:
            if not alagado and dist[v] == -1:
                dist[v] = dist[u] + 1
                fila.append(v)
    return "SEMCAMINHO"