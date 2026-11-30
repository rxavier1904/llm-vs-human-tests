"""Análise do estudo: QP1, QP2, QP3 e controle de contaminação.

Responsável: Ton

Uso (ambiente de análise, ver analysis/README.md):
    python analysis/analise.py            # gera analysis/tables/*.csv e analysis/figures/*.png
    jupyter notebook analysis/analise.ipynb

Entradas: results/metrics.csv, results/mutants.csv, results/llm_generations.csv.

Comparação pareada (seção 3.9 da Entrega 2): para cada módulo, a suíte humana
contra a média das gerações válidas do LLM. Só entram módulos que têm as duas.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
TABLES = ROOT / "analysis" / "tables"
FIGURES = ROOT / "analysis" / "figures"

# Módulos fora da análise (decisão da equipe, registrar o motivo no artigo)
EXCLUDED_MODULES: list[str] = []

QP1_METRICS = {
    "line_coverage": "Cobertura de linha",
    "branch_coverage": "Cobertura de branch",
    "mutation_score": "Mutation score",
    "assertion_density": "Densidade de asserções",
}

HUMAN_COLOR = "#4C72B0"
LLM_COLOR = "#DD8452"


# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------

def load() -> dict[str, pd.DataFrame]:
    data = {
        "metrics": pd.read_csv(RESULTS / "metrics.csv"),
        "mutants": pd.read_csv(RESULTS / "mutants.csv"),
        "generations": pd.read_csv(RESULTS / "llm_generations.csv"),
    }
    for name, df in data.items():
        data[name] = df[~df["module"].isin(EXCLUDED_MODULES)].copy()
    data["metrics"]["label"] = data["metrics"].apply(module_label, axis=1)
    return data


def module_label(row: pd.Series) -> str:
    """'python-dateutil' + 'dateutil/easter.py' -> 'python-dateutil/easter'."""
    return f"{row['repo']}/{Path(row['module']).stem}"


def paired(metrics: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por módulo: métrica humana, média e desvio das gerações do LLM, diferença."""
    human = metrics[metrics["suite"] == "human"].set_index("label")
    llm = metrics[metrics["suite"] == "llm"].groupby("label")
    rows = []
    for label in sorted(set(human.index) & set(llm.groups)):
        gens = llm.get_group(label)
        row = {"module": label, "llm_generations": len(gens)}
        for metric in QP1_METRICS:
            h = human.at[label, metric]
            mean = gens[metric].mean()
            row[f"{metric}_human"] = h
            row[f"{metric}_llm"] = round(mean, 4)
            row[f"{metric}_llm_std"] = round(gens[metric].std(ddof=0), 4)
            row[f"{metric}_diff"] = round(mean - h, 4)
        rows.append(row)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# QP1: eficácia
# ---------------------------------------------------------------------------

def qp1_tests(pairs: pd.DataFrame) -> pd.DataFrame:
    """Wilcoxon pareado (bilateral) por métrica, com medianas e mediana das diferenças."""
    rows = []
    for metric, name in QP1_METRICS.items():
        sub = pairs[[f"{metric}_human", f"{metric}_llm"]].dropna()
        diffs = sub[f"{metric}_llm"] - sub[f"{metric}_human"]
        row = {
            "métrica": name,
            "n_módulos": len(sub),
            "mediana_humana": sub[f"{metric}_human"].median(),
            "mediana_llm": sub[f"{metric}_llm"].median(),
            "mediana_diferença (llm - humana)": diffs.median(),
            "llm_maior": int((diffs > 0).sum()),
            "humana_maior": int((diffs < 0).sum()),
            "empates": int((diffs == 0).sum()),
            "wilcoxon_W": None,
            "p_valor": None,
        }
        # o Wilcoxon descarta empates; com menos de 5 pares não nulos o teste não informa nada
        if (diffs != 0).sum() >= 5:
            result = stats.wilcoxon(sub[f"{metric}_llm"], sub[f"{metric}_human"],
                                    zero_method="wilcox", alternative="two-sided")
            row["wilcoxon_W"] = float(result.statistic)
            row["p_valor"] = float(result.pvalue)
        rows.append(row)
    return pd.DataFrame(rows).round(4)


def qp1_boxplot(pairs: pd.DataFrame):
    fig, axes = plt.subplots(1, len(QP1_METRICS), figsize=(4 * len(QP1_METRICS), 4))
    for ax, (metric, name) in zip(axes, QP1_METRICS.items()):
        values = [pairs[f"{metric}_human"].dropna(), pairs[f"{metric}_llm"].dropna()]
        box = ax.boxplot(values, tick_labels=["Humana", "LLM"], patch_artist=True, widths=0.5)
        for patch, color in zip(box["boxes"], [HUMAN_COLOR, LLM_COLOR]):
            patch.set_facecolor(color)
            patch.set_alpha(0.6)
        # linhas ligando os pares do mesmo módulo
        for h, l in zip(pairs[f"{metric}_human"], pairs[f"{metric}_llm"]):
            ax.plot([1, 2], [h, l], color="gray", alpha=0.4, linewidth=0.8, marker="o", markersize=3)
        ax.set_title(name)
        if metric != "assertion_density":
            ax.set_ylim(-0.02, 1.02)
    fig.suptitle(f"QP1: suíte humana vs. média das gerações do LLM (n = {len(pairs)} módulos)")
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# QP1: variação entre as 3 gerações
# ---------------------------------------------------------------------------

def generation_variation(metrics: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por módulo x métrica: valores de cada geração, amplitude e posição frente à humana.

    `lado` resume se a conclusão depende da geração sorteada:
    "todas acima" / "todas abaixo" / "todas iguais" da humana, ou "misto".
    """
    human = metrics[metrics["suite"] == "human"].set_index("label")
    llm = metrics[metrics["suite"] == "llm"]
    rows = []
    for label, gens in llm.groupby("label"):
        if label not in human.index:
            continue
        gens = gens.sort_values("generation")
        for metric, name in QP1_METRICS.items():
            values = gens[metric].dropna()
            if values.empty:
                continue
            h = human.at[label, metric]
            above, below = int((values > h).sum()), int((values < h).sum())
            if above == len(values):
                side = "todas acima"
            elif below == len(values):
                side = "todas abaixo"
            elif above == below == 0:
                side = "todas iguais"
            else:
                side = "misto"
            row = {"module": label, "métrica": name, "humana": h}
            for g, v in zip(gens["generation"].astype(int), gens[metric]):
                row[f"gen{g}"] = v
            row.update({
                "min": values.min(),
                "max": values.max(),
                "amplitude": values.max() - values.min(),
                "desvio": values.std(ddof=0),
                "gerações acima da humana": above,
                "gerações abaixo da humana": below,
                "lado": side,
            })
            rows.append(row)
    return pd.DataFrame(rows).round(4)


def generation_variation_summary(variation: pd.DataFrame) -> pd.DataFrame:
    """Por métrica: amplitude mediana/máxima entre gerações e em quantos módulos o lado muda."""
    rows = []
    for name, sub in variation.groupby("métrica", sort=False):
        rows.append({
            "métrica": name,
            "n_módulos": len(sub),
            "amplitude_mediana": sub["amplitude"].median(),
            "amplitude_máxima": sub["amplitude"].max(),
            "módulo da amplitude máxima": sub.loc[sub["amplitude"].idxmax(), "module"],
            "módulos com lado misto": int((sub["lado"] == "misto").sum()),
            "todas acima": int((sub["lado"] == "todas acima").sum()),
            "todas abaixo": int((sub["lado"] == "todas abaixo").sum()),
            "todas iguais": int((sub["lado"] == "todas iguais").sum()),
        })
    return pd.DataFrame(rows).round(4)


def generation_plot(variation: pd.DataFrame):
    """Por métrica: cada módulo com as 3 gerações do LLM (pontos) e a suíte humana (traço)."""
    metrics = list(QP1_METRICS.values())
    modules = sorted(variation["module"].unique())
    fig, axes = plt.subplots(len(metrics), 1, figsize=(max(8, 0.9 * len(modules) + 2), 3 * len(metrics)),
                             sharex=True)
    gen_cols = [c for c in variation.columns if c.startswith("gen")]
    for ax, name in zip(axes, metrics):
        sub = variation[variation["métrica"] == name].set_index("module")
        for i, module in enumerate(modules):
            if module not in sub.index:
                continue
            r = sub.loc[module]
            vals = [r[c] for c in gen_cols if pd.notna(r[c])]
            ax.vlines(i, min(vals), max(vals), color=LLM_COLOR, alpha=0.4, linewidth=3)
            ax.scatter([i] * len(vals), vals, color=LLM_COLOR, s=22, zorder=3,
                       label="Gerações do LLM" if i == 0 else None)
            ax.hlines(r["humana"], i - 0.3, i + 0.3, color=HUMAN_COLOR, linewidth=2.5, zorder=4,
                      label="Suíte humana" if i == 0 else None)
        ax.set_ylabel(name, fontsize=9)
        if name != QP1_METRICS["assertion_density"]:
            ax.set_ylim(-0.02, 1.05)
        ax.grid(axis="y", alpha=0.3)
    axes[0].legend(loc="lower left", fontsize=8)
    axes[-1].set_xticks(range(len(modules)), modules, rotation=35, ha="right", fontsize=8)
    fig.suptitle("Variação entre as 3 gerações do LLM, por módulo")
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# QP2: tipos de defeito
# ---------------------------------------------------------------------------

def qp2_survival(mutants: pd.DataFrame, modules: list[str] | None = None) -> pd.DataFrame:
    """Taxa de sobrevivência por categoria de operador e suíte.

    Para o LLM, a taxa é a média das gerações (cada geração é uma suíte).
    Incompetentes ficam fora; timeout conta como morto.
    """
    df = mutants[mutants["status"] != "incompetent"].copy()
    if modules is not None:
        df = df[df["module"].isin(modules)]
    df["survived"] = df["status"] == "survived"
    df["generation"] = df["generation"].fillna(0)
    per_suite = (df.groupby(["suite", "generation", "category"])
                   .agg(mutantes=("survived", "size"), sobreviventes=("survived", "sum"))
                   .reset_index())
    per_suite["taxa"] = per_suite["sobreviventes"] / per_suite["mutantes"]
    table = (per_suite.groupby(["category", "suite"])
                      .agg(taxa=("taxa", "mean"), mutantes=("mutantes", "sum"))
                      .unstack("suite"))
    table.columns = [f"{a}_{b}" for a, b in table.columns]
    if {"taxa_human", "taxa_llm"} <= set(table.columns):
        table["diferença (llm - humana)"] = table["taxa_llm"] - table["taxa_human"]
    return table.round(4).sort_values(table.columns[0], ascending=False)


def qp2_bar(survival: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(9, 4.5))
    categories = survival.index.tolist()
    x = range(len(categories))
    width = 0.4
    ax.bar([i - width / 2 for i in x], survival.get("taxa_human", 0), width, label="Humana", color=HUMAN_COLOR)
    if "taxa_llm" in survival:
        ax.bar([i + width / 2 for i in x], survival["taxa_llm"], width, label="LLM", color=LLM_COLOR)
    ax.set_xticks(list(x), categories, rotation=30, ha="right")
    ax.set_ylabel("Taxa de sobrevivência")
    ax.set_ylim(0, 1)
    ax.set_title("QP2: mutantes sobreviventes por categoria de operador")
    ax.legend()
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# QP3: validade
# ---------------------------------------------------------------------------

def qp3_validity(generations: pd.DataFrame) -> dict[str, float]:
    g = generations
    initial = g["tests_initial"].sum()
    summary = {
        "gerações": len(g),
        "gerações coletadas (%)": g["collected"].mean() * 100,
        "gerações válidas (%)": g["valid"].mean() * 100,
        "iterações de correção (média)": g["iterations_used"].mean(),
        "testes iniciais": initial,
        "testes finais": g["tests_final"].sum(),
        "removidos por falha (%)": g["tests_removed_failing"].sum() / initial * 100 if initial else None,
        "removidos por flaky (%)": g["tests_removed_flaky"].sum() / initial * 100 if initial else None,
    }
    return {k: round(float(v), 2) if v is not None else None for k, v in summary.items()}


def qp3_by_iteration(generations: pd.DataFrame) -> pd.DataFrame:
    """Testes que passam após k iterações, em % dos testes da geração inicial.

    Uma geração que parou antes de k (já passava) mantém o último valor.
    """
    cols = [f"tests_passing_iter{k}" for k in range(4)]
    filled = generations[cols].ffill(axis=1)
    rate = filled.div(generations["tests_initial"].where(generations["tests_initial"] > 0), axis=0) * 100
    return pd.DataFrame({
        "iteração": range(4),
        "testes que passam (% do inicial, média)": rate.mean().round(2).values,
        "gerações já sem falhas (%)": [
            round(((generations["iterations_used"] <= k) & generations["collected"]).mean() * 100, 2)
            for k in range(4)
        ],
    })


# ---------------------------------------------------------------------------
# Controle de contaminação
# ---------------------------------------------------------------------------

def contamination(metrics: pd.DataFrame) -> pd.DataFrame:
    llm = metrics[metrics["suite"] == "llm"]
    return (llm.groupby("label")[["similarity_text", "similarity_names"]]
               .agg(["mean", "max"]).round(4))


# ---------------------------------------------------------------------------

def main() -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    data = load()
    pairs = paired(data["metrics"])
    print(f"Módulos com suíte humana e do LLM: {len(pairs)}")
    if pairs.empty:
        print("Ainda não há módulos com as duas suítes medidas.")
        return

    pairs.to_csv(TABLES / "qp1_pares.csv", index=False)
    qp1 = qp1_tests(pairs)
    qp1.to_csv(TABLES / "qp1_wilcoxon.csv", index=False)
    print("\nQP1\n", qp1.to_string(index=False))
    qp1_boxplot(pairs).savefig(FIGURES / "qp1_boxplots.png", dpi=150)

    variation = generation_variation(data["metrics"])
    variation.to_csv(TABLES / "qp1_variacao_geracoes.csv", index=False)
    variation_summary = generation_variation_summary(variation)
    variation_summary.to_csv(TABLES / "qp1_variacao_resumo.csv", index=False)
    print("\nQP1 (variação entre gerações)\n", variation_summary.to_string(index=False))
    generation_plot(variation).savefig(FIGURES / "qp1_geracoes.png", dpi=150)

    paired_modules = data["metrics"].loc[data["metrics"]["label"].isin(pairs["module"]), "module"].unique().tolist()
    survival = qp2_survival(data["mutants"], paired_modules)
    survival.to_csv(TABLES / "qp2_sobrevivencia.csv")
    print("\nQP2\n", survival.to_string())
    qp2_bar(survival).savefig(FIGURES / "qp2_categorias.png", dpi=150)

    validity = qp3_validity(data["generations"])
    pd.Series(validity).to_csv(TABLES / "qp3_validade.csv", header=["valor"])
    by_iteration = qp3_by_iteration(data["generations"])
    by_iteration.to_csv(TABLES / "qp3_iteracoes.csv", index=False)
    print("\nQP3\n", pd.Series(validity).to_string(), "\n", by_iteration.to_string(index=False))

    control = contamination(data["metrics"])
    control.to_csv(TABLES / "controle_similaridade.csv")
    print("\nControle\n", control.to_string())


if __name__ == "__main__":
    main()
