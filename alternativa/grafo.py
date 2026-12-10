class _TabelaHash:
    def __init__(self, capacidade_inicial=16):
        self.capacidade = capacidade_inicial
        self.tamanho = 0
        self.tabelas = [[] for _ in range(capacidade_inicial)] # [chave, indice]

    def _hash(self, chave):
        texto = str(chave)
        h = 0
        base = 131
        for ch in texto:
            h = (h * base + ord(ch)) % self.capacidade
        return h

    def _redimencionar(self):
        tabelas_antigas = self.tabelas
        self.capacidade *= 2
        self.tamanho = 0
        self.tabelas = [[] for _ in range(self.capacidade)]

        for tabela in tabelas_antigas:
            for chave, indice in tabela:
                self.inserir(chave, indice)
        
    def inserir(self, chave, indice):
        if(self.tamanho + 1) / self.capacidade > 0.7:
            self._redimencionar()
        
        pos = self._hash(chave)
        tabela = self.tabelas[pos]

        for par in tabela:
            if par[0] == chave:
                par[1] = indice
                return
        
        tabela.append([chave, indice])
        self.tamanho += 1

    def obter(self, chave):
        pos = self._hash(chave)
        for k, indice in self.tabelas[pos]:
            if k == chave:
                return indice
        return None

class Grafo:
    def __init__(self, pontos=None):
        self.pontos = []
        self.ubs = []
        self.arestas = [] # [[cod_vizinho, min, alagado], ...]
        self.indice_pontos = _TabelaHash()     

        if pontos:
            for cod in pontos:
                self.add_ponto(cod)

    def add_ponto(self, cod, ubs=False):
        if self.indice_pontos.obter(cod) is not None:
            return False

        novo_indice = len(self.pontos)
        self.pontos.append(cod)
        self.ubs.append(ubs)
        self.arestas.append([])
        self.indice_pontos.inserir(cod, novo_indice)
        return True

    def existe_ponto(self, cod):
        return self.indice_pontos.obter(cod) is not None

    def existe_aresta(self, a, b):
        i = self.indice_pontos.obter(a)
        j = self.indice_pontos.obter(b)

        if i is None or j is None:
            return False

        for vizinho, _, _ in self.arestas[i]:
            if vizinho == j:
                return True
        return False

    def add_aresta(self, inicio, seguinte, min, bidirecional=True):
        i = self.indice_pontos.obter(inicio)
        j = self.indice_pontos.obter(seguinte)

        if i is None or j is None:
            return False

        self.arestas[i].append([j, min, False])
        if bidirecional:
            self.arestas[j].append([i, min, False])

    def exibir(self):
        for i in range(len(self.pontos)):
            print(f"ponto {self.pontos[i]} (UBS={self.ubs[i]}): {self.arestas[i]}")

class _MinHeap:
    def __init__(self):
        self.dados = []

    def esta_vazio(self):
        return len(self.dados) == 0

    def inserir(self, distancia, indice):
        self.dados.append([distancia, indice])
        self._subir(len(self.dados) - 1)

    def remover_min(self):
        if len(self.dados) == 0:
            return None
        minimo = self.dados[0]
        ultimo = self.dados.pop()
        if len(self.dados) > 0:
            self.dados[0] = ultimo
            self._descer(0)
        return minimo

    def _subir(self, idx):
        while idx > 0:
            pai = (idx - 1) // 2
            if self.dados[idx][0] < self.dados[pai][0]:
                self.dados[idx], self.dados[pai] = self.dados[pai], self.dados[idx]
                idx = pai
            else:
                break

    def _descer(self, idx):
        n = len(self.dados)
        while True:
            menor = idx
            esq = 2 * idx + 1
            dir = 2 * idx + 2

            if esq < n and self.dados[esq][0] < self.dados[menor][0]:
                menor = esq
            if dir < n and self.dados[dir][0] < self.dados[menor][0]:
                menor = dir

            if menor != idx:
                self.dados[idx], self.dados[menor] = self.dados[menor], self.dados[idx]
                idx = menor
            else:
                break

class Dijkstra:
    def __init__(self, grafo):
        self.grafo = grafo

    def calcular(self, origem, destino=None, ignorar_alagados=False):
        idx_origem = self.grafo.indice_pontos.obter(origem)
        if idx_origem is None:
            return (float('inf'), []) if destino is not None else ([], [])

        idx_destino = None
        if destino is not None:
            idx_destino = self.grafo.indice_pontos.obter(destino)
            if idx_destino is None:
                return (float('inf'), [])

        n = len(self.grafo.pontos)
        distancias = [float('inf')] * n
        anteriores = [None] * n
        visitados = [False] * n

        distancias[idx_origem] = 0
        heap = _MinHeap()
        heap.inserir(0, idx_origem)

        while not heap.esta_vazio():
            dist_atual, u = heap.remover_min()

            if visitados[u]:
                continue
            visitados[u] = True

            if idx_destino is not None and u == idx_destino:
                break

            for vizinho, peso, alagado in self.grafo.arestas[u]:
                if ignorar_alagados and alagado:
                    continue
                if visitados[vizinho]:
                    continue

                nova_dist = dist_atual + peso
                if nova_dist < distancias[vizinho]:
                    distancias[vizinho] = nova_dist
                    anteriores[vizinho] = u
                    heap.inserir(nova_dist, vizinho)

        if destino is not None:
            caminho = self._reconstruir_caminho(anteriores, idx_origem, idx_destino)
            return distancias[idx_destino], caminho

        return distancias, anteriores

    def _reconstruir_caminho(self, anteriores, idx_origem, idx_destino):
        if anteriores[idx_destino] is None and idx_origem != idx_destino:
            return []

        caminho = []
        atual = idx_destino
        while atual is not None:
            caminho.append(self.grafo.pontos[atual])
            if atual == idx_origem:
                break
            atual = anteriores[atual]

        caminho.reverse()
        return caminho
