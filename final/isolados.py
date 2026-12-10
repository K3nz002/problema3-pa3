from grafo import *


def intercalar(esq, dir):
    resultado = []
    i = 0
    j = 0
    while i < len(esq) and j < len(dir):
        if esq[i] <= dir[j]:
            resultado.append(esq[i])
            i += 1
        else:
            resultado.append(dir[j])
            j += 1
    while i < len(esq):
        resultado.append(esq[i])
        i += 1
    while j < len(dir):
        resultado.append(dir[j])
        j += 1
    return resultado


def merge_sort(v):
    if len(v) <= 1:
        return v
    meio = len(v) // 2
    esq = merge_sort(v[:meio])
    dir = merge_sort(v[meio:])
    return intercalar(esq, dir)


def isolados(grafo):
    n = len(grafo.pontos)
    visitado = [False] * n
    fila = []
    inicio = 0

    # todas as UBS entram na fila de uma vez (BFS com varias origens)
    for i in range(n):
        if grafo.ubs[i]:
            visitado[i] = True
            fila.append(i)

    while inicio < len(fila):
        u = fila[inicio]
        inicio += 1
        for v, _, alagado in grafo.arestas[u]:
            if not alagado and not visitado[v]:
                visitado[v] = True
                fila.append(v)

    sem_caminho = []
    for i in range(n):
        if not visitado[i]:
            sem_caminho.append(grafo.pontos[i])

    sem_caminho = merge_sort(sem_caminho)

    linhas = [str(len(sem_caminho))]
    for cod in sem_caminho:
        linhas.append(cod)
    return "\n".join(linhas)