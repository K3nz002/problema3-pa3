from grafo import *

def ponto(grafo, cod, tipo=None):
    ubs = (tipo == "UBS")
    if grafo.add_ponto(cod, ubs):
        return "OK"
    return "DUPLICADO"