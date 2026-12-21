"""Métricas comuns à ordenação (benchmark/) e à busca (busca/).

Um objeto Metricas guarda os contadores de UMA execução e é passado como
argumento para cada algoritmo (POO, aula 15). Não há estado global: cada
execução cria o seu objeto, então não é preciso lembrar de zerar nada.

Os campos comparacoes, acessos e trocas equivalem ao struct Contagem de
ordenamento.h (qtdComparacoes, qtdAcessos, qtdTrocas). Em C cada função
devolvia um Contagem e somava os das chamadas recursivas; aqui todas as
chamadas somam no mesmo objeto.

Decoradores (baseados na aula 13, "Decoradores em Python": wrapper com
*args, **kwargs e @wraps, podendo ser empilhados):
  - contar_comparacao: cada chamada da função conta 1 comparação;
  - rastrear_chamadas: cada chamada (inclusive recursiva) conta 1 chamada;
  - medir_tempo:       soma em tempo_s o tempo da chamada mais externa.
Os três procuram o objeto Metricas entre os argumentos da função decorada,
então servem para qualquer assinatura (ordenação ou busca).

Uso típico:

    m = Metricas()
    quick_sort(dados, m)
    m.comparacoes, m.trocas, m.acessos, m.chamadas, m.tempo_s
"""

import time
from functools import wraps


class Metricas:
    """Acumula comparações, trocas, acessos, chamadas e tempo de uma execução."""

    def __init__(self):
        self.zera()

    def zera(self):
        self.comparacoes = 0
        self.trocas = 0
        self.acessos = 0
        self.chamadas = 0
        self.tempo_s = 0.0

    def conta_acessos(self, qtd):
        """Equivale a `total.qtdAcessos += qtd` no código C."""
        self.acessos += qtd

    def conta_trocas(self, qtd=1):
        """Equivale a `total.qtdTrocas += qtd` no código C."""
        self.trocas += qtd

    def como_dict(self):
        return {
            "tempo_s": self.tempo_s,
            "comparacoes": self.comparacoes,
            "chamadas": self.chamadas,
            "trocas": self.trocas,
            "acessos": self.acessos,
        }

    def __repr__(self):
        campos = ", ".join(f"{k}={v}" for k, v in self.como_dict().items())
        return f"Metricas({campos})"


def _acha_metricas(args, kwargs):
    """Devolve o objeto Metricas passado para a função decorada."""
    m = kwargs.get("metricas")
    if isinstance(m, Metricas):
        return m
    for a in args:
        if isinstance(a, Metricas):
            return a
    raise TypeError("a função decorada precisa receber um objeto Metricas")


def contar_comparacao(funcao):
    """Decorador para funções de comparação: cada chamada conta 1 comparação.

    Diferença em relação ao C: lá o contador era incrementado à mão, e em
    alguns pontos (insertionSort, quickSort) nem toda comparação feita era
    contada. Aqui toda chamada da função de comparação é contada.
    """
    @wraps(funcao)
    def wrapper(*args, **kwargs):
        _acha_metricas(args, kwargs).comparacoes += 1
        return funcao(*args, **kwargs)
    return wrapper


def rastrear_chamadas(funcao):
    """Conta cada chamada (inclusive as recursivas) em metricas.chamadas.

    Segue o formato do decorador registrar da aula 13, mas, em vez de
    imprimir, soma 1 no contador.
    """
    @wraps(funcao)
    def wrapper(*args, **kwargs):
        _acha_metricas(args, kwargs).chamadas += 1
        return funcao(*args, **kwargs)
    return wrapper


def medir_tempo(funcao):
    """Soma em metricas.tempo_s o tempo da chamada mais externa.

    Baseado no medir_tempo da aula 13 (time.perf_counter() antes e depois
    da chamada), com duas mudanças:
      1. o tempo vai para metricas.tempo_s em vez de ser impresso, para
         poder ir para o CSV;
      2. em funções recursivas só a chamada mais externa é medida
         (contador profundidade); sem isso o tempo seria medido de novo
         a cada chamada recursiva.
    """
    profundidade = 0

    @wraps(funcao)
    def wrapper(*args, **kwargs):
        nonlocal profundidade
        if profundidade > 0:
            return funcao(*args, **kwargs)
        metricas = _acha_metricas(args, kwargs)
        profundidade += 1
        inicio = time.perf_counter()
        try:
            return funcao(*args, **kwargs)
        finally:
            metricas.tempo_s += time.perf_counter() - inicio
            profundidade -= 1

    return wrapper
