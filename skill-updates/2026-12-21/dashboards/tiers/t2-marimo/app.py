import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium", app_title="T2 · marimo reattivo")


@app.cell
def _():
    import marimo as mo
    import altair as alt
    import duckdb
    from pathlib import Path

    # CSV di appoggio: copia locale del dataset (data/gapminder.csv).
    # Se manca, si legge la fonte remota la prima volta.
    LOCAL = Path(__file__).resolve().parents[2] / "data" / "gapminder.csv"
    REMOTE = ("https://raw.githubusercontent.com/plotly/datasets/"
              "master/gapminderDataFiveYear.csv")
    SRC = str(LOCAL) if LOCAL.exists() else REMOTE
    return alt, duckdb, LOCAL, REMOTE, SRC, mo


@app.cell
def _(SRC, duckdb):
    import pandas as pd

    con = duckdb.connect()
    df = con.execute(
        f"SELECT country, continent, year, pop, lifeExp, gdpPercap "
        f"FROM read_csv_auto('{SRC}') ORDER BY year, country"
    ).df()
    pd.set_option("display.max_rows", 200)
    return con, df


@app.cell
def _(df, mo):
    anni = sorted(df["year"].unique().tolist())
    continenti = ["tutti"] + sorted(df["continent"].unique().tolist())
    controllo_anno = mo.ui.slider(
        steps=anni, value=anni[-1], label="anno", show_value=True,
    )
    controllo_continente = mo.ui.dropdown(
        options=continenti, value="tutti", label="continente",
    )
    controllo_soglia = mo.ui.slider(
        start=30, stop=90, step=1, value=65, label="soglia vita attesa (anni)",
        show_value=True,
    )
    mo.hstack([controllo_anno, controllo_continente, controllo_soglia],
              justify="start", gap=1.5)
    return anni, continenti, controllo_anno, controllo_continente, controllo_soglia


@app.cell
def _(controllo_anno, controllo_continente, controllo_soglia, df, mo):
    anno = controllo_anno.value
    cont = controllo_continente.value
    soglia = controllo_soglia.value

    cur = df[df["year"] == anno]
    if cont != "tutti":
        cur = cur[cur["continent"] == cont]
    base = df[(df["year"] == 1952) & (
        df["continent"] == cont if cont != "tutti" else df["continent"].notna())]

    vita = cur["lifeExp"].mean()
    gdp = cur["gdpPercap"].mean()
    sotto = int((cur["lifeExp"] < soglia).sum())
    delta = vita - base["lifeExp"].mean()

    mo.hstack([
        mo.stat(value=f"{len(cur)}", label="paesi", bordered=True),
        mo.stat(value=f"{vita:.1f}", label="vita media (anni)", bordered=True),
        mo.stat(value=f"{gdp:,.0f}".replace(",", "."), label="PIL p.c. medio ($)", bordered=True),
        mo.stat(value=f"{sotto}", label=f"sotto {soglia} anni", bordered=True,
                caption=f"{100*sotto/max(1,len(cur)):.0f}% del filtro"),
        mo.stat(value=f"{delta:+.1f}", label="Δ vs 1952 (anni)", bordered=True),
    ], justify="start", gap=1)
    return anno, cont, cur, delta, gdp, sotto, soglia, vita


@app.cell
def _(alt, anno, cont, cur, mo):
    COLORS = {"Asia": "#1c7ed6", "Europe": "#2f9e44", "Africa": "#e03131",
              "Americas": "#f08c00", "Oceania": "#868e96"}
    scala = alt.Scale(domain=[k for k in COLORS], range=[v for v in COLORS.values()])
    chart = (
        alt.Chart(cur)
        .mark_circle(size=70)
        .encode(
            x=alt.X("gdpPercap:Q", scale=alt.Scale(type="log"),
                    axis=alt.Axis(values=[100, 1000, 10000, 100000],
                                  format=",.0f"),
                    title="PIL pro capite (log)"),
            y=alt.Y("lifeExp:Q", title="vita attesa"),
            color=alt.Color("continent:N", scale=scala, title="continente"),
            tooltip=["country:N", "lifeExp:Q", "gdpPercap:Q", "pop:Q"],
        )
        .properties(width="container", height=380,
                    title=f"vita attesa vs PIL · {anno} · {cont}")
        .configure_axis(gridColor="#333", labelColor="#adb5bd", titleColor="#adb5bd")
        .configure_view(strokeWidth=0)
    )
    mo.ui.altair_chart(chart)
    return COLORS, chart, scala


@app.cell
def _(cur, mo):
    top = cur.sort_values("gdpPercap", ascending=False).head(12)
    mo.ui.table(
        top[["country", "continent", "lifeExp", "gdpPercap", "pop"]].reset_index(drop=True),
        selection=None,
        label=" primi 12 per PIL pro capite",
    )
    return (top,)


@app.cell
def _(SRC, mo):
    mo.md(f"""
    ---
    **Tier 2 · marimo**: ogni cella è reattiva, muovere uno slider ricalcola solo
    le celle che dipendono da quel valore. Fonte dati: `{SRC}`.
    Il file è un normale `.py`: si legge, si edita e si reviewea come codice.
    """)
    return


if __name__ == "__main__":
    app.run()
