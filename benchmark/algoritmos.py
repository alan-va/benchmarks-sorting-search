"""Algoritmos de ordenação instrumentados.

insertion_sort, selection_sort e quick_sort são portes para Python das
funções insertionSort, selectionSort e quickSort de ordenamento.c (Alan).
A lógica, os nomes das variáveis e os pontos onde acessos e trocas são
contados seguem o código C. merge_sort NÃO existe no código C; foi escrito
aqui porque o enunciado do projeto 1.1 pede.

Assinatura comum (como em C, mas com valores padrão):
    f(valores, metricas, lim_inf=0, lim_sup=None, compara=crescente)
ordena valores[lim_inf..lim_sup] IN-PLACE e devolve a lista. As métricas
(o antigo struct Contagem) são somadas no objeto metricas.Metricas recebido;
o tempo é medido pelo decorador @medir_tempo.

Convenção das funções de comparação (igual ao C): compara(x, y, metricas)
devolve True quando x e y estão FORA de ordem, ou seja, quando x deve vir
depois.
"""

import os
import sys

# metricas.py fica na pasta acima (é compartilhado com busca/).
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from metricas import contar_comparacao, medir_tempo, rastrear_chamadas  # noqa: E402


# ---------------------------------------------- funções de comparação/modo
@contar_comparacao
def crescente(x, y, metricas):
    return x > y


@contar_comparacao
def decrescente(x, y, metricas):
    return x < y


def _troca(valores, i, j, metricas):
    """Equivale à função interna troca(); conta 1 troca e 4 acessos."""
    valores[i], valores[j] = valores[j], valores[i]
    metricas.conta_trocas()
    metricas.conta_acessos(4)


def _limites(valores, lim_inf, lim_sup):
    if lim_sup is None:
        lim_sup = len(valores) - 1
    return lim_inf, lim_sup


# ---------------------------------------------- insertionSort (ordenamento.c)
@medir_tempo
def insertion_sort(valores, metricas, lim_inf=0, lim_sup=None, compara=crescente):
    lim_inf, lim_sup = _limites(valores, lim_inf, lim_sup)
    for i in range(lim_inf + 1, lim_sup + 1):
        t = valores[i]
        metricas.conta_acessos(1)
        j = i - 1
        while j >= lim_inf and compara(valores[j], t, metricas):
            valores[j + 1] = valores[j]
            j -= 1
            metricas.conta_acessos(2)
            metricas.conta_trocas()
        valores[j + 1] = t
        metricas.conta_acessos(1)
        metricas.conta_trocas()          # no C: "nesse caso insercao"
    return valores


# ---------------------------------------------- selectionSort (ordenamento.c)
@medir_tempo
def selection_sort(valores, metricas, lim_inf=0, lim_sup=None, compara=crescente):
    lim_inf, lim_sup = _limites(valores, lim_inf, lim_sup)
    for i in range(lim_inf, lim_sup + 1):
        ind_correto = i
        for j in range(i + 1, lim_sup + 1):
            metricas.conta_acessos(2)
            if compara(valores[ind_correto], valores[j], metricas):
                ind_correto = j
        if i != ind_correto:
            _troca(valores, i, ind_correto, metricas)
    return valores


# ---------------------------------------------- quickSort (ordenamento.c)
@rastrear_chamadas
def _quick_sort_rec(valores, lim_inf, lim_sup, compara, metricas):
    # Pivô = elemento do meio; partição de Hoare (dois índices que se
    # cruzam), exatamente como no C.
    if lim_inf < lim_sup:
        i, j = lim_inf, lim_sup
        meio = (lim_sup + 1 - lim_inf) // 2
        pivo = valores[lim_inf + meio]
        metricas.conta_acessos(1)
        while True:
            metricas.conta_acessos(2)
            while compara(pivo, valores[i], metricas):
                i += 1
            while compara(valores[j], pivo, metricas):
                j -= 1
            if i <= j:
                _troca(valores, i, j, metricas)
                i += 1
                j -= 1
            if i > j:
                break
        if j > lim_inf:
            _quick_sort_rec(valores, lim_inf, j, compara, metricas)
        if i < lim_sup:
            _quick_sort_rec(valores, i, lim_sup, compara, metricas)


@medir_tempo
def quick_sort(valores, metricas, lim_inf=0, lim_sup=None, compara=crescente):
    lim_inf, lim_sup = _limites(valores, lim_inf, lim_sup)
    _quick_sort_rec(valores, lim_inf, lim_sup, compara, metricas)
    return valores


# Pior caso, com pivô na extremidade, apenas para teste.
# Provoca RecursionError já com n = 500 (por conta dos decoradores).
@rastrear_chamadas
def _quick_sort_rec_pior(valores, lim_inf, lim_sup, compara, metricas):
    if lim_inf < lim_sup:
        i, j = lim_inf, lim_sup
        #meio = (lim_sup + 1 - lim_inf) // 2
        pivo = valores[lim_inf]
        metricas.conta_acessos(1)
        while True:
            metricas.conta_acessos(2)
            while compara(pivo, valores[i], metricas):
                i += 1
            while compara(valores[j], pivo, metricas):
                j -= 1
            if i <= j:
                _troca(valores, i, j, metricas)
                i += 1
                j -= 1
            if i > j:
                break
        if j > lim_inf:
            _quick_sort_rec_pior(valores, lim_inf, j, compara, metricas)
        if i < lim_sup:
            _quick_sort_rec_pior(valores, i, lim_sup, compara, metricas)


@medir_tempo
def quick_sort_pior(valores, metricas, lim_inf=0, lim_sup=None, compara=crescente):
    lim_inf, lim_sup = _limites(valores, lim_inf, lim_sup)
    _quick_sort_rec_pior(valores, lim_inf, lim_sup, compara, metricas)
    return valores


# ---------------------------------------------- merge sort (NÃO está no C)
def _intercala(valores, ini, meio, fim, compara, metricas):
    esq = valores[ini:meio + 1]
    dir_ = valores[meio + 1:fim + 1]
    metricas.conta_acessos(fim + 1 - ini)                 # cópia para os auxiliares
    i = j = 0
    k = ini
    while i < len(esq) and j < len(dir_):
        metricas.conta_acessos(2)
        # "not compara(esq, dir)" == esq <= dir em ordem crescente: estável
        if not compara(esq[i], dir_[j], metricas):
            valores[k] = esq[i]
            i += 1
        else:
            valores[k] = dir_[j]
            j += 1
        metricas.conta_acessos(1)
        k += 1
    while i < len(esq):
        valores[k] = esq[i]
        metricas.conta_acessos(1)
        i += 1
        k += 1
    while j < len(dir_):
        valores[k] = dir_[j]
        metricas.conta_acessos(1)
        j += 1
        k += 1


@rastrear_chamadas
def _merge_sort_rec(valores, ini, fim, compara, metricas):
    if ini < fim:
        meio = (ini + fim) // 2
        _merge_sort_rec(valores, ini, meio, compara, metricas)
        _merge_sort_rec(valores, meio + 1, fim, compara, metricas)
        _intercala(valores, ini, meio, fim, compara, metricas)


@medir_tempo
def merge_sort(valores, metricas, lim_inf=0, lim_sup=None, compara=crescente):
    lim_inf, lim_sup = _limites(valores, lim_inf, lim_sup)
    _merge_sort_rec(valores, lim_inf, lim_sup, compara, metricas)
    return valores


ALGORITMOS = {
    "insertion_sort": insertion_sort,
    "selection_sort": selection_sort,
    "quicksort": quick_sort,
    "merge_sort": merge_sort,
}
