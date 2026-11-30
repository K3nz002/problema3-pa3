class Grafo:
    def __init__(self, pontos):
        self.pontos = list(pontos)
        self.arestas = [[] for _ in range(len(pontos))] # vertice: [[vizinho, min]]

    def add_aresta(self, inicio, seguinte, min, bidirecional=True):
        i = self.pontos.index(inicio)
        j = self.potos.index(seguinte)
        self.arestas[i].append([j, min])
        if bidirecional:
            self.arestas[j].append([i, min])

    def exibir(self):
        for i in range(self.num_vertices):
            print(f"pontos: {i}: {self.arestas[i]}")