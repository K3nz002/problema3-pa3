from unicodedata import bidirectional
from grafo import *

def trecho(grafo, pont_a, pont_b, min):
    if not grafo.existe_ponto(pont_a) or not grafo.existe_ponto(pont_b):
        return "NAOEXISTE"
    if pont_a == pont_b or min <= 0:
        return "INVALIDO"
    if grafo.existe_aresta(pont_a, pont_b):
        return "DUPLICADO"
    
    grafo.add_aresta(pont_a, pont_b, min, bidirectional=True)
    return "OK"
    