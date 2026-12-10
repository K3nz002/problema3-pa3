"""Funcoes compartilhadas por testes/testar.py e medicoes/medir.py.

Codigo de teste (fora do nucleo): pode usar estruturas prontas do Python.
Roda o programa exatamente pelo executar.txt, como a professora vai rodar.
"""
import os
import re
import shlex
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MATERIAL = os.path.join(RAIZ, "material_alunos_P3", "material_alunos_P3_v3")
VERSOES = {"inicial": 1, "final": 2}  # linha do executar.txt (0 = compilacao)
# no medicoes.csv o enunciado exige os nomes "alternativa" e "final"
NOME_NO_CSV = {"inicial": "alternativa", "final": "final"}
PADRAO_TEMPO = re.compile(r"^TEMPO_MS (\d+\.\d{3})$")


def ler_executar():
    caminho = os.path.join(RAIZ, "executar.txt")
    with open(caminho, encoding="utf-8-sig") as arq:
        linhas = [l.rstrip("\r\n") for l in arq]
    if len(linhas) != 3:
        raise SystemExit(f"executar.txt precisa ter exatamente 3 linhas (tem {len(linhas)})")
    for i in (1, 2):
        if "{arquivo}" not in linhas[i]:
            raise SystemExit(f"executar.txt: a linha {i + 1} nao tem {{arquivo}}")
    return linhas


def montar_comando(versao, arquivo):
    """Transforma a linha do executar.txt numa lista de argumentos.

    O 'python' do comando e trocado pelo interpretador que esta rodando este
    script: no Windows, 'python' pode cair no atalho da Microsoft Store.
    Nao usa shell=True para que a memoria medida seja a do Python, e nao a do cmd.exe.
    """
    linha = ler_executar()[VERSOES[versao]]
    partes = shlex.split(linha, posix=False)
    partes = [p[1:-1] if len(p) >= 2 and p[0] == p[-1] == '"' else p for p in partes]
    partes = [arquivo if p == "{arquivo}" else p for p in partes]
    if partes and partes[0].lower() in ("python", "python3", "py"):
        partes[0] = sys.executable
    return partes


def _pico_memoria_windows(processo):
    """Pico de memoria (PeakWorkingSetSize) do processo filho, em MB."""
    import ctypes
    from ctypes import wintypes

    class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD),
            ("PageFaultCount", wintypes.DWORD),
            ("PeakWorkingSetSize", ctypes.c_size_t),
            ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
            ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t),
            ("PeakPagefileUsage", ctypes.c_size_t),
        ]

    contadores = PROCESS_MEMORY_COUNTERS()
    contadores.cb = ctypes.sizeof(contadores)
    ok = ctypes.windll.kernel32.K32GetProcessMemoryInfo(
        wintypes.HANDLE(int(processo._handle)), ctypes.byref(contadores), contadores.cb
    )
    if not ok:
        return None
    return contadores.PeakWorkingSetSize / (1024 * 1024)


def rodar(versao, arquivo, limite_s=300):
    """Roda uma versao num arquivo de operacoes.

    Devolve um dicionario com: terminou, codigo_saida, saida (lista de linhas),
    erro (texto da saida de erro), tempo_ms (do TEMPO_MS, ou None), memoria_mb.
    """
    comando = montar_comando(versao, arquivo)
    processo = subprocess.Popen(
        comando, cwd=RAIZ, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    try:
        saida, erro = processo.communicate(timeout=limite_s)
    except subprocess.TimeoutExpired:
        processo.kill()
        processo.communicate()
        return {"terminou": False, "codigo_saida": None, "saida": [], "erro": "",
                "tempo_ms": None, "memoria_mb": None}

    memoria = None
    if os.name == "nt":
        memoria = _pico_memoria_windows(processo)
    else:
        import resource
        # ru_maxrss acumula todos os filhos ja terminados; no Linux vem em KB
        memoria = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024

    texto_saida = saida.decode("utf-8", errors="replace")
    texto_erro = erro.decode("utf-8", errors="replace")
    tempo_ms = None
    for linha in texto_erro.splitlines():
        m = PADRAO_TEMPO.match(linha.strip())
        if m:
            tempo_ms = float(m.group(1))

    return {
        "terminou": True,
        "codigo_saida": processo.returncode,
        "saida": texto_saida.splitlines(),  # ignora diferenca \r\n x \n
        "erro": texto_erro,
        "tempo_ms": tempo_ms,
        "memoria_mb": memoria,
    }
