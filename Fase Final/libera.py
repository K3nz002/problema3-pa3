from grafo import *

def mudar_alagado(self, a, b, alagar):
    if not self.existe_ponto(a) or not self.existe_ponto(b):
        return "NAOEXISTE"
    i = self.pontos.index(a)
    j = self.pontos.index(b)
    ida = None
    for aresta in self.arestas[i]:
        if aresta[0] == j:
            ida = aresta
            break
    if ida is None:          # cobre a == b também
        return "NAOEXISTE"
    if ida[2] == alagar:
        return "JA"
    ida[2] = alagar
    for aresta in self.arestas[j]:
        if aresta[0] == i:
            aresta[2] = alagar
            break
    return "OK"
        