from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st


def read_prices(file):
    try:
        df = pd.read_csv(file)
    except (ValueError, UnicodeError):
        st.error("Проверьте кодировку и формат CSV.")
        st.stop()
    if "price_gbp" not in df or df.empty:
        st.error("В CSV нужен столбец price_gbp с прогнозами.")
        st.stop()
    prices = pd.to_numeric(df["price_gbp"], errors="coerce")
    if not np.isfinite(prices).all() or (prices < 0).any():
        st.error("В price_gbp должны быть числа от нуля и выше без пропусков.")
        st.stop()
    return prices


st.set_page_config(page_title="Airbnb · Лондон", layout="wide")
st.title("Цена ночи в Лондоне")
st.caption("Прогнозы модели Airbnb · фунты за ночь")

examples = Path(__file__).parent / "examples"
with st.expander("Загрузить свои прогнозы"):
    st.write("В каждом CSV нужен столбец price_gbp. Одна строка соответствует одному объявлению.")
    left, right = st.columns(2)
    reference = left.file_uploader("Базовая выборка", type="csv")
    current = right.file_uploader("Новая выборка", type="csv")

groups = {}
if reference is not None:
    groups["Базовая"] = reference
if current is not None:
    groups["Новая"] = current

if not groups:
    st.write("Пример из тестовой выборки. В первой группе жильё для 1–2 гостей, во второй — для 3 и более. Обе группы за одну дату.")
    groups = {"1–2 гостя": examples / "reference.csv", "3 и более": examples / "current.csv"}
elif len(groups) == 1:
    st.info("Для сравнения добавьте второй CSV.")

prices = pd.DataFrame({name: read_prices(file) for name, file in groups.items()})
summary = prices.describe(percentiles=[0.5, 0.9]).T[["count", "mean", "50%", "90%"]]
summary.columns = ["Объявления", "Средняя, £", "Медиана, £", "90-й процентиль, £"]
summary["Объявления"] = summary["Объявления"].astype(int)
st.dataframe(summary.round(2), width="stretch")

edges = np.histogram_bin_edges(prices.stack(), bins=25)
shares = []
for name in groups:
    values = prices[name].dropna()
    counts, _ = np.histogram(values, bins=edges)
    shares.append(pd.DataFrame({
        "Группа": name,
        "От": edges[:-1],
        "До": edges[1:],
        "Доля": counts / len(values),
    }))

color = alt.Color("Группа:N", scale=alt.Scale(domain=list(groups), range=["#2764AF", "#D26722"]),
                  legend=alt.Legend(orient="top", title=None))
histogram = alt.Chart(pd.concat(shares, ignore_index=True)).mark_bar(opacity=0.65).encode(
    x=alt.X("От:Q", bin="binned", title="Цена за ночь, £"),
    x2="До:Q",
    y=alt.Y("Доля:Q", stack=None, axis=alt.Axis(format=".0%"), title="Доля объявлений"),
    color=color,
    tooltip=["Группа:N", alt.Tooltip("От:Q", format=".2f"), alt.Tooltip("До:Q", format=".2f"),
             alt.Tooltip("Доля:Q", format=".1%")],
)

quantiles = prices.quantile([0.1, 0.25, 0.5, 0.75, 0.9]).rename_axis("Квантиль").reset_index()
long = quantiles.melt(id_vars="Квантиль", var_name="Группа", value_name="Цена")
curve = alt.Chart(long).mark_line(point=True).encode(
    x=alt.X("Квантиль:Q", axis=alt.Axis(format=".0%", values=[0.1, 0.25, 0.5, 0.75, 0.9]),
            title="Доля объявлений"),
    y=alt.Y("Цена:Q", title="Цена за ночь, £"),
    color=color,
    tooltip=["Группа:N", alt.Tooltip("Квантиль:Q", format=".0%"), alt.Tooltip("Цена:Q", format=".2f")],
)

left, right = st.columns(2)
left.subheader("Распределение цен")
left.altair_chart(histogram, width="stretch")
right.subheader("Цены по процентилям")
right.altair_chart(curve, width="stretch")
right.caption("На отметке 50% показана медиана. У 90% объявлений прогноз не выше значения на отметке 90%.")
