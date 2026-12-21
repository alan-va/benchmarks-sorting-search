"""Algoritmos de busca com métricas (Projeto 1.1 - MAT01126).

Contém:
  - busca_sequencial          O(n)
  - busca_binaria_iterativa   O(log n)
  - busca_binaria_recursiva   O(log n)

Cada função recebe um objeto Metricas (de ../metricas.py), onde soma as comparações feitas
entre a chave e elementos da lista. O decorador @rastrear_chamadas conta
quantas vezes a função foi chamada (para a versão recursiva, isso é a
profundidade da recursão + 1 por busca).

Convenção de contagem (SUPOSIÇÃO, ver README):
  cada teste "chave == v[i]" ou "chave < v[i]" conta 1 comparação.
  As buscas binárias seguem o material da aula 4 ("Algoritmos iterativos
  e recursivos", seção 8, Prof. Rudnei Dias da Cunha), acrescidas só do
  parâmetro metricas e dos contadores.
  Na busca binária, cada passo faz 1 comparação (igualdade) e, se não
  achou, mais 1 (menor que). Assim o pior caso fica perto de 2*log2(n).
"""

import os
import sys

# Metricas e os decoradores ficam em ../metricas.py, compartilhado com a
# ordenação (benchmark/). Ver lá a explicação de cada decorador.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from metricas import medir_tempo, rastrear_chamadas  # noqa: E402


@medir_tempo
@rastrear_chamadas
def busca_sequencial(lista, chave, metricas):
    """Percorre a lista do início ao fim. Devolve o índice ou -1."""
    for i in range(len(lista)):
        metricas.comparacoes += 1
        if lista[i] == chave:
            return i
    return -1


@medir_tempo
@rastrear_chamadas
def busca_binaria_iterativa(lista, chave, metricas):
    """Busca binária em lista ordenada crescente. Devolve o índice ou -1."""
    inicio, fim = 0, len(lista) - 1
    while inicio <= fim:
        meio = (inicio + fim) // 2
        metricas.comparacoes += 1
        if lista[meio] == chave:
            return meio
        metricas.comparacoes += 1
        if lista[meio] < chave:
            inicio = meio + 1
        else:
            fim = meio - 1
    return -1


@medir_tempo
@rastrear_chamadas
def busca_binaria_recursiva(lista, chave, metricas, inicio=0, fim=None):
    """Busca binária recursiva em lista ordenada crescente. Devolve o índice ou -1."""
    if fim is None:
        fim = len(lista) - 1
    if inicio > fim:
        return -1
    meio = (inicio + fim) // 2
    metricas.comparacoes += 1
    if lista[meio] == chave:
        return meio
    metricas.comparacoes += 1
    if lista[meio] < chave:
        return busca_binaria_recursiva(lista, chave, metricas, meio + 1, fim)
    return busca_binaria_recursiva(lista, chave, metricas, inicio, meio - 1)


ALGORITMOS = {
    "busca_sequencial": busca_sequencial,
    "busca_binaria_iterativa": busca_binaria_iterativa,
    "busca_binaria_recursiva": busca_binaria_recursiva,
}
