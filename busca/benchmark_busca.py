"""Benchmark das buscas: gera resultados_busca.csv.

Uso: python benchmark_busca.py
Para mudar tamanhos, repetições etc., edite as constantes abaixo.

Para cada tamanho n, monta uma lista ordenada de n inteiros distintos
(números pares 0, 2, 4, ...) e faz CONSULTAS buscas em cada cenário:
  - presente: chave sorteada entre os elementos da lista (caso médio)
  - ausente:  chave ímpar sorteada, que nunca está na lista (pior caso)
Repete REPETICOES vezes e grava uma linha por (algoritmo, cenário, n,
repetição) com a MÉDIA por busca de tempo, comparações e chamadas.
"""

import csv
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from busca import ALGORITMOS  # noqa: E402  (também põe ../ no sys.path)
from metricas import Metricas  # noqa: E402

TAMANHOS = [100, 500, 1_000, 5_000, 10_000, 50_000, 100_000, 500_000, 1_000_000]
REPETICOES = 5
CONSULTAS = 200
SEMENTE = 42
SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados_busca.csv")

CAMPOS = ["tipo", "algoritmo", "cenario", "n", "repeticao",
          "tempo_s", "comparacoes", "chamadas"]


def gera_chaves(n, cenario, qtd, rng):
    if cenario == "presente":
        return [2 * rng.randrange(n) for _ in range(qtd)]
    return [2 * rng.randrange(n) + 1 for _ in range(qtd)]  # ímpar: ausente


def roda(tamanhos, repeticoes, consultas, saida):
    rng = random.Random(SEMENTE)
    sys.setrecursionlimit(10_000)
    with open(saida, "w", newline="", encoding="utf-8") as arq:
        escritor = csv.DictWriter(arq, fieldnames=CAMPOS)
        escritor.writeheader()
        for n in tamanhos:
            lista = list(range(0, 2 * n, 2))
            for cenario in ("presente", "ausente"):
                for rep in range(1, repeticoes + 1):
                    chaves = gera_chaves(n, cenario, consultas, rng)
                    for nome, func in ALGORITMOS.items():
                        m = Metricas()
                        for chave in chaves:
                            idx = func(lista, chave, m)
                            # confere o resultado
                            esperado = chave // 2 if cenario == "presente" else -1
                            assert idx == esperado, (nome, n, chave, idx)
                        escritor.writerow({
                            "tipo": "busca",
                            "algoritmo": nome,
                            "cenario": cenario,
                            "n": n,
                            "repeticao": rep,
                            "tempo_s": f"{m.tempo_s / consultas:.9f}",
                            "comparacoes": f"{m.comparacoes / consultas:.2f}",
                            "chamadas": f"{m.chamadas / consultas:.2f}",
                        })
#            print(f"n={n} pronto", flush=True)


def main():
    roda(TAMANHOS, REPETICOES, CONSULTAS, SAIDA)
    print(f"CSV salvo em {SAIDA}")


if __name__ == "__main__":
    main()
