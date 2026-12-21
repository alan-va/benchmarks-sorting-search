# Benchmarks de ordenação e busca

Código e resultados do Projeto 1.1 da disciplina MAT01126 (UFRGS).

Implementações em Python puro, instrumentadas para contar comparações, trocas,
acessos ao vetor e chamadas recursivas, além de medir o tempo de execução.

- **Ordenação:** insertion sort, selection sort, quicksort e merge sort
- **Busca:** busca sequencial e busca binária (iterativa e recursiva)

As versões de insertion sort, selection sort e quicksort foram traduzidas de uma
implementação anterior em C: [https://github.com/alan-va/basic-sorting].

## Estrutura

```
metricas.py                 classe Metricas e decoradores de contagem e tempo
benchmark/
  algoritmos.py             algoritmos de ordenação
  benchmark.py              experimentos de ordenação
  resultados.csv            resultados (gerado pelo benchmark.py)
busca/
  busca.py                  algoritmos de busca
  benchmark_busca.py        experimentos de busca
  resultados_busca.csv      resultados (gerado pelo benchmark_busca.py)
graficos/
  graficos.py               gera os gráficos a partir dos dois CSVs
  figuras/                  gráficos em PNG (gerados pelo graficos.py)
```

## Como rodar

Os experimentos usam apenas Python 3, sem bibliotecas externas:

```
python benchmark/benchmark.py
python busca/benchmark_busca.py
```

Cada script grava um CSV com uma linha por execução. Os tamanhos de entrada, o
número de repetições e a semente aleatória (42) são constantes no início de cada
script.

Os gráficos precisam de `matplotlib` e `numpy`, e devem ser gerados depois dos
experimentos, porque leem os CSVs:

```
pip install matplotlib numpy
python graficos/graficos.py
```

São gerados seis gráficos em escala log-log (tempo, comparações, trocas e acessos
para a ordenação; tempo e comparações para a busca), com curvas teóricas de
referência partindo do mesmo ponto. O que se compara é a inclinação: uma série
paralela a uma curva tem aquela ordem de crescimento.
