# problema3-pa3

Problema 3 de Projeto Aplicado III (UnDF): "Quando chove, por onde se chega à UBS?". Grupo 7.

## Linguagem e versão

- **Python 3.14** (testado com Python 3.14.10, no Windows 11).
- Não há dependências externas nem etapa de compilação.

## Como executar

Todos os comandos rodam a partir da **raiz do repositório**.

O arquivo [`executar.txt`](executar.txt) segue o padrão pedido pela professora, com três linhas:

```
-
python "alternativa/main.py" {arquivo}
python "final/main.py" {arquivo}
```

| Linha | Conteúdo |
|---|---|
| 1 | Comando de compilação. Python não compila, por isso `-` |
| 2 | Versão **inicial**, que é a alternativa descartada exigida pelo enunciado |
| 3 | Versão **final** |

Exemplo, com o arquivo do croqui:

```
python "final/main.py" material_alunos_P3/material_alunos_P3_v3/pequeno.txt
```

O programa lê o arquivo de operações inteiro antes de executar. Depois escreve as respostas na saída padrão, uma por operação, e `TEMPO_MS valor` na saída de erro, com o tempo gasto só com as operações, em milissegundos e com três casas decimais.

> No Windows, se o comando `python` abrir a Microsoft Store, use `py` no lugar de `python` em todos os comandos deste README.

## Versões

| Versão | Pasta | O que muda |
|---|---|---|
| Inicial (alternativa) | `alternativa/` | Pontos buscados por varredura da lista (O(V)); UBSPROX com Dijkstra sem heap (O(V²)) |
| Final | `final/` | Pontos buscados por tabela hash própria (O(1) em média); melhorias de desempenho |

As duas versões respondem às mesmas operações com as mesmas respostas. Só muda o custo.

## Testes

O tester roda o programa **pelo `executar.txt`**, do mesmo jeito que a correção, e confere cada resposta:

```
python testes/testar.py
```

Ele confere:

1. se o programa terminou dentro do limite e saiu sem erro;
2. se a saída de erro tem exatamente uma linha `TEMPO_MS` com três casas decimais;
3. se cada resposta bate com uma implementação de referência (`testes/referencia.py`). A ROTA aceita qualquer caminho de menor tempo: confere-se o tempo e se o caminho é válido naquele momento.

Antes de testar o programa, o tester confere a própria referência contra os gabaritos da professora (`pequeno_esperado.txt` e `pequeno_criticos_esperado.txt`).

Arquivos testados por padrão:

| Arquivo | O que cobre |
|---|---|
| `pequeno.txt` | O croqui da professora |
| Variante do `pequeno.txt` | Com BOM, quebras de linha `\r\n`, tabs e espaços sobrando |
| `testes/casos_borda.txt` | Casos que o croqui não cobre: mapa vazio, ordem de verificação do TRECHO, empate de UBS, trecho alagado continua no mapa, códigos minúsculos |

Outras formas de rodar:

| Comando | O que faz |
|---|---|
| `python testes/testar.py --cargas` | Inclui as 4 cargas, conferidas pela referência |
| `python testes/testar.py --cargas 1000 5000` | Só as cargas escolhidas |
| `python testes/testar.py --versao final` | Só uma versão (`inicial` ou `final`) |
| `python testes/testar.py arquivo.txt` | Um arquivo qualquer, como o da apresentação |

A implementação de referência usa estruturas prontas do Python (dict, heapq, sorted). Ela é **código de teste**, fora do núcleo, como o enunciado permite. O núcleo (`alternativa/` e `final/`) não usa nenhuma.

## Medições

O script de medições roda as cargas pelo `executar.txt` e mostra no terminal as três execuções de cada carga e a mediana:

```
python medicoes/medir.py --salvar
```

**Sem `--salvar`**, o resultado aparece só no terminal e nada é gravado. **Com `--salvar`**, ele também grava `medicoes/medicoes.csv` no formato exigido pelo enunciado (`arquivo;versao;execucao;tempo_ms;memoria_mb`). No csv, a versão inicial aparece como `alternativa`.

| Comando | O que faz |
|---|---|
| `python medicoes/medir.py --carga 1000` | Só uma carga (`1000`, `5000`, `20000` ou `50000`) |
| `python medicoes/medir.py --versao final` | Só uma versão (`inicial` ou `final`) |

As rodadas com `--salvar` se completam: cada uma só substitui as linhas da carga e da versão que ela mediu.

**Tabela de medições do relatório (seção 5):** sai de `python medicoes/medir.py --salvar`. A tabela do terminal traz, para cada carga e versão, a mediana das três execuções, que é o número usado no relatório.

### Método de medição

O método é o mesmo para as duas versões.

- **Tempo (`tempo_ms`):** o valor que o próprio programa escreve em `TEMPO_MS`. É medido com `time.perf_counter()` só em volta do laço que executa as operações, depois de o arquivo já ter sido lido. Ficam de fora a leitura do arquivo e o início do interpretador.
- **Memória (`memoria_mb`):** o pico de memória do processo, `PeakWorkingSetSize` do Windows. É lido com `GetProcessMemoryInfo` logo depois que o programa termina, e convertido para MB. Inclui o interpretador Python, que é igual nas duas versões, então a diferença entre elas vem das estruturas de dados.
- **Execuções:** cada carga é executada 3 vezes em cada versão, e o relatório usa a mediana.
- **Limite:** 5 minutos por execução. Execuções que passam do limite são interrompidas e registradas como `NAO_TERMINOU` em `tempo_ms` e `memoria_mb`.

## Uso de IA

- Uso do Gemini para saber como implementar grafo em python
- Uso do Gemini para implementar tabela hash
- Uso do Gemini para implementar o algoritmo de Dijkstra
- Uso do Gemini para implementar a main e as de teste