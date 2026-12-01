class Grafo:
    def __init__(self, pontos=None):
        self.pontos = []
        self.ubs = []
        self.arestas = [] # [[cod_vizinho, min, alagado], ...]

        if pontos:
            for cod in pontos:
                self.add_ponto(cod)

    def add_ponto(self, cod, ubs=False):
        if cod in self.pontos:
            return False

        self.pontos.append(cod)
        self.ubs.append(ubs)
        self.arestas.append([])
        return True

    def existe_ponto(self, cod):
        return cod in self.pontos

    def existe_aresta(self, a, b):
        i = self.pontos.index(a)
        j = self.pontos.index(b)
        for vizinho, _, _ in self.arestas[i]:
            if vizinho == j:
                return True
        return False

    def add_aresta(self, inicio, seguinte, min, bidirecional=True):
        i = self.pontos.index(inicio)
        j = self.pontos.index(seguinte)
        self.arestas[i].append([j, min, False])
        if bidirecional:
            self.arestas[j].append([i, min, False])

    def exibir(self):
        for i in range(len(self.pontos)):
            print(f"ponto {self.pontos[i]} (UBS={self.ubs[i]}): {self.arestas[i]}")