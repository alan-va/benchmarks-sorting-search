"""
Gera os graficos comparativos do benchmark (projeto 1.1).

Uso: python graficos.py   (le os CSVs abaixo, grava em ./figuras, eixos log-log)

Entradas (colunas extras sao ignoradas):
    ordenacao: ../benchmark/resultados.csv (gerado por benchmark.py)
               tipo,algoritmo,cenario,n,repeticao,tempo_s,comparacoes,chamadas,trocas,acessos
    busca:     ../busca/resultados_busca.csv
               tipo,algoritmo,cenario,n,repeticao,tempo_s,comparacoes,chamadas (medias por busca)

Saidas (PNG, 150 dpi):
    ordenacao_{tempo,comparacoes,trocas,acessos}.png, busca_tempo.png, busca_comparacoes.png

Curvas teoricas: c*f(n) com f = n, n log n, n^2 (ordenacao) e log n, n (busca).
A constante c e escolhida para que todas as curvas partam do mesmo ponto
(media geometrica das medicoes no menor n do painel). Assim o que importa e a
INCLINACAO: uma serie paralela a uma curva tem aquela ordem de crescimento.
"""
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# Cores fixas por algoritmo (nunca dependem da ordem em que aparecem no CSV).
CORES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
MARCADORES = ["o", "s", "^", "D", "v", "P"]
ORDEM_ORDENACAO = ["Merge Sort", "Quick Sort", "Insertion Sort", "Selection Sort"]
ORDEM_BUSCA = ["Busca sequencial", "Busca binária iterativa", "Busca binária recursiva"]
NOMES_CENARIO = {"presente": "Elemento presente", "ausente": "Elemento ausente"}
# Nomes curtos usados pelo benchmark -> nomes exibidos nos graficos.
NOMES_ALG = {"merge_sort": "Merge Sort", "quicksort": "Quick Sort", "quick_sort": "Quick Sort",
             "insertion_sort": "Insertion Sort", "selection_sort": "Selection Sort",
             "busca_sequencial": "Busca sequencial",
             "busca_binaria_iterativa": "Busca binária iterativa",
             "busca_binaria_recursiva": "Busca binária recursiva"}
NOMES_DIST = {"aleatoria": "Lista aleatória", "ordenada": "Lista ordenada",
              "invertida": "Lista invertida"}
TEXTO, TEXTO2, GRADE, REF = "#191919", "#666666", "#e6e6e6", "#8a8a8a"

REFERENCIAS_ORDENACAO = [
    ("O(n)", lambda n: n, (0, (1, 2))),
    ("O(n log n)", lambda n: n * np.log2(n), (0, (5, 2))),
    ("O(n²)", lambda n: n.astype(float) ** 2, (0, (8, 2, 1, 2))),
]
REFERENCIAS_BUSCA = [
    ("O(log n)", lambda n: np.log2(n), (0, (5, 2))),
    ("O(n)", lambda n: n.astype(float), (0, (1, 2))),
]

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": TEXTO2, "axes.labelcolor": TEXTO,
    "xtick.color": TEXTO2, "ytick.color": TEXTO2, "axes.titleweight": "bold",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRADE, "grid.linewidth": 0.8,
    "figure.facecolor": "white", "axes.facecolor": "white",
})


METRICAS = ["tempo_s", "comparacoes", "trocas", "acessos"]


def ler_csv(caminho, chaves):
    """Agrupa as repeticoes e devolve {chave: {n: {metrica: media}}}.
    So entram as metricas presentes no arquivo (trocas/acessos sao opcionais)."""
    acc = defaultdict(lambda: defaultdict(list))
    with open(caminho, newline="", encoding="utf-8") as f:
        leitor = csv.DictReader(f)
        metricas = [m for m in METRICAS if m in leitor.fieldnames]
        for linha in leitor:
            k = tuple(NOMES_ALG.get(linha[c], linha[c]) for c in chaves)
            acc[k][int(linha["n"])].append([float(linha[m]) for m in metricas])
    return {k: {n: dict(zip(metricas, np.mean(v, axis=0))) for n, v in sorted(d.items())}
            for k, d in acc.items()}


def ordenar(nomes, preferida):
    return [a for a in preferida if a in nomes] + sorted(set(nomes) - set(preferida))


def desenha_painel(ax, series, cores, referencias):
    """series: {algoritmo: (ns, ys)}. Desenha medicoes e curvas teoricas."""
    todos_n = np.unique(np.concatenate([s[0] for s in series.values()]))
    n0 = todos_n.min()
    y0 = [ys[ns == n0][0] for ns, ys in series.values() if n0 in ns and ys[ns == n0][0] > 0]
    ancora = float(np.exp(np.mean(np.log(y0)))) if y0 else 1.0
    n_ref = np.geomspace(n0, todos_n.max(), 100)

    for nome, f, estilo in referencias:
        y_ref = ancora * f(n_ref) / f(np.array([n0]))[0]
        ax.plot(n_ref, y_ref, color=REF, lw=1.2, ls=estilo, zorder=1)
        ax.annotate(nome, (n_ref[-1], y_ref[-1]), xytext=(4, 0), textcoords="offset points",
                    va="center", fontsize=8.5, color=TEXTO2)

    for nome, (ns, ys) in series.items():
        cor, marc = cores[nome]
        ax.plot(ns, ys, color=cor, lw=2, marker=marc, ms=6, mec="white", mew=1,
                label=nome, zorder=3)

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.margins(x=0.02)


def legenda(fig, eixos, n_ref_label):
    handles, labels = eixos[0].get_legend_handles_labels()
    handles.append(plt.Line2D([], [], color=REF, lw=1.2, ls=(0, (5, 2))))
    labels.append(n_ref_label)
    fig.legend(handles, labels, loc="lower center", ncol=len(labels), frameon=False,
               bbox_to_anchor=(0.5, -0.01))


def figuras_por_grupo(dados, ordem, nomes_grupo, referencias, prefixo, titulo, legenda_ref,
                      saida):
    """dados: {(algoritmo, grupo): {n: (tempo, comp)}}. Um painel por grupo,
    uma figura por metrica."""
    algs = ordenar({a for a, _ in dados}, ordem)
    cores = {a: (CORES[i % len(CORES)], MARCADORES[i % len(MARCADORES)]) for i, a in enumerate(algs)}
    grupos = ordenar({g for _, g in dados}, list(nomes_grupo))
    presentes = set().union(*(m for d in dados.values() for m in d.values()))
    for idx, escala, rotulo, sufixo, nome_metrica in [
        ("tempo_s", 1e6 if prefixo == "busca" else 1,
         "Tempo médio (µs)" if prefixo == "busca" else "Tempo médio (s)",
         "tempo", "tempo de execução"),
        ("comparacoes", 1, "Comparações", "comparacoes", "número de comparações"),
        ("trocas", 1, "Trocas", "trocas", "número de trocas"),
        ("acessos", 1, "Acessos ao array", "acessos", "acessos ao array"),
    ]:
        if idx not in presentes:
            continue
        fig, eixos = plt.subplots(1, len(grupos), figsize=(4.6 * max(len(grupos), 2), 4.6),
                                  sharey=True, squeeze=False)
        eixos = eixos[0]
        for ax, g in zip(eixos, grupos):
            series = {}
            for a in algs:
                if (a, g) in dados:
                    d = dados[(a, g)]
                    series[a] = (np.array(list(d)), escala * np.array([v[idx] for v in d.values()]))
                    if not (series[a][1] > 0).any():
                        del series[a]  # ex.: Merge Sort pode nao registrar trocas
            if series:
                desenha_painel(ax, series, cores, referencias)
            ax.set_title(nomes_grupo.get(g, g), color=TEXTO)
            ax.set_xlabel("Tamanho da entrada (n)")
        eixos[0].set_ylabel(rotulo)
        fig.suptitle(f"{titulo}: {nome_metrica} × tamanho da entrada",
                     fontsize=13, fontweight="bold", color=TEXTO, x=0.01, ha="left")
        legenda(fig, eixos, legenda_ref)
        fig.tight_layout(rect=(0, 0.07, 1, 1))
        arquivo = saida / f"{prefixo}_{sufixo}.png"
        fig.savefig(arquivo, dpi=150, bbox_inches="tight")
        plt.close(fig)
        print("gravado", arquivo)


def graficos_ordenacao(caminho, saida):
    dados = ler_csv(caminho, ["algoritmo", "cenario"])
    figuras_por_grupo(dados, ORDEM_ORDENACAO, NOMES_DIST, REFERENCIAS_ORDENACAO, "ordenacao",
                      "Ordenação", "curvas teóricas (mesmo ponto de partida)", saida)


def graficos_busca(caminho, saida):
    dados = ler_csv(caminho, ["algoritmo", "cenario"])
    figuras_por_grupo(dados, ORDEM_BUSCA, NOMES_CENARIO, REFERENCIAS_BUSCA, "busca",
                      "Busca", "curvas teóricas (mesmo ponto de partida)", saida)


def main():
    base = Path(__file__).parent
    saida = base / "figuras"
    saida.mkdir(exist_ok=True)
    graficos_ordenacao(base.parent / "benchmark" / "resultados.csv", saida)
    graficos_busca(base.parent / "busca" / "resultados_busca.csv", saida)


if __name__ == "__main__":
    main()
