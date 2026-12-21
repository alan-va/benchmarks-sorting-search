"""Benchmark dos algoritmos de ordenação.

Mede tempo, comparações, chamadas recursivas, trocas e acessos ao array
(as três últimas métricas vêm do struct Contagem de ordenamento.h) para vários
tamanhos de entrada e distribuições (aleatória, ordenada, invertida),
com repetições, e salva tudo em CSV (uma linha por execução).

Uso: python benchmark.py
Para mudar tamanhos, repetições etc., edite as constantes abaixo.
"""

import csv
import os
import random
import statistics

from algoritmos import ALGORITMOS  # também põe a pasta acima no sys.path
from metricas import Metricas

TAMANHOS = [100, 500, 1000, 2000, 5000]
REPETICOES = 5
SEMENTE = 42
SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados.csv")
DISTRIBUICOES = ("aleatoria", "ordenada", "invertida")


def gerar_entrada(n, distribuicao, rng):
    if distribuicao == "aleatoria":
        return [rng.randint(0, 10 * n) for _ in range(n)]
    if distribuicao == "ordenada":
        return list(range(n))
    if distribuicao == "invertida":
        return list(range(n, 0, -1))
    raise ValueError(f"distribuição desconhecida: {distribuicao}")


def executar(tamanhos, repeticoes, semente):
    rng = random.Random(semente)
    linhas = []
    for n in tamanhos:
        for dist in DISTRIBUICOES:
            for rep in range(1, repeticoes + 1):
                # Mesma entrada para todos os algoritmos nesta repetição.
                base = gerar_entrada(n, dist, rng)
                esperado = sorted(base)
                for nome, func in ALGORITMOS.items():
                    metricas = Metricas()
                    resultado = func(base.copy(), metricas)
                    m = metricas.como_dict()
                    if resultado != esperado:
                        raise AssertionError(f"{nome} ordenou errado (n={n}, {dist})")
                    linhas.append({
                        "tipo": "ordenacao",
                        "algoritmo": nome,
                        "cenario": dist,
                        "n": n,
                        "repeticao": rep,
                        "tempo_s": f"{m['tempo_s']:.6f}",
                        "comparacoes": m["comparacoes"],
                        "chamadas": m["chamadas"],
                        "trocas": m["trocas"],
                        "acessos": m["acessos"],
                    })
                print(f"n={n:>6} {dist:<10} rep {rep}/{repeticoes} ok")
    return linhas


def salvar_csv(linhas, caminho):
    campos = list(linhas[0].keys())
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)


def resumo(linhas):
    """Imprime média de tempo e de comparações por (algoritmo, distribuição, n)."""
    grupos = {}
    for l in linhas:
        chave = (l["algoritmo"], l["cenario"], l["n"])
        grupos.setdefault(chave, []).append(l)
    print(f"\n{'algoritmo':<15}{'distrib.':<11}{'n':>7}{'tempo médio (s)':>17}{'comparações (média)':>22}")
    for (alg, dist, n), ls in sorted(grupos.items()):
        t = statistics.mean(float(l["tempo_s"]) for l in ls)
        c = statistics.mean(l["comparacoes"] for l in ls)
        print(f"{alg:<15}{dist:<11}{n:>7}{t:>17.5f}{c:>22.0f}")


def main():
    linhas = executar(TAMANHOS, REPETICOES, SEMENTE)
    salvar_csv(linhas, SAIDA)
    resumo(linhas)
    print(f"\n{len(linhas)} linhas salvas em {SAIDA}")


if __name__ == "__main__":
    main()
