# Tablero de Alpha Vantage (AAPL semanal) en Streamlit
# Herramientas de Visualización · Unidad III
# Evaluación: tablero publicado con tu propia API · Jairo Pacindo Piña
# Estudiante: Marco Alexander Banda Pérez (125054766)
# Base: BOWadapter/HerramientasVisualizacion (repositorio del docente).
# API: la de la evaluación EC.02.02 ("Tu API"): Alpha Vantage,
# TIME_SERIES_WEEKLY, símbolo AAPL. NO es la API de Banxico.
#
#     pip install -r requirements.txt
#     streamlit run dashboard_alphavantage.py
#
# LA LLAVE NO VA EN ESTE ARCHIVO NI EN EL REPOSITORIO.
# En tu equipo: crea la carpeta .streamlit y dentro un archivo secrets.toml
# con una sola línea:
#     alphavantage_key = "pega-aqui-tu-llave"
# Al publicar en Streamlit Community Cloud: pega esa misma línea en la
# sección de secretos de la app. El archivo secrets.toml nunca se sube
# al repositorio. Sin llave, el tablero muestra un mensaje claro y se
# detiene: no usa datos de ejemplo ni datos guardados.
#
# Límites del plan gratuito de Alpha Vantage: 25 peticiones por día,
# máximo 5 por minuto. La consulta va con @st.cache_data para no
# gastar el límite cada vez que se mueve un control.

import os
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import requests
import seaborn as sns
import streamlit as st

# ─── Paleta del curso ──────────────────────────────────────────────────
GRIS = "#B9C3D1"
AZUL = "#1C4C9A"
CUALI = ["#E69F00", "#56B4E9", "#009E73", "#0072B2"]
sns.set_theme(style="whitegrid")

BASE_DIR = Path(__file__).parent
API_URL = "https://www.alphavantage.co/query"

st.set_page_config(page_title="Tablero Alpha Vantage · AAPL", layout="wide")


# ─── La llave ──────────────────────────────────────────────────────────
def leer_llave():
    try:
        if "alphavantage_key" in st.secrets:
            return str(st.secrets["alphavantage_key"]).strip()
    except Exception:
        pass  # todavía no existe el archivo de secretos
    if os.environ.get("ALPHAVANTAGE_API_KEY"):
        return os.environ["ALPHAVANTAGE_API_KEY"].strip()
    return None


LLAVE = leer_llave()


# ─── La consulta ───────────────────────────────────────────────────────
@st.cache_data(ttl=3600, show_spinner=False)
def consultar(symbol="AAPL", llave=None):
    params = {
        "function": "TIME_SERIES_WEEKLY",
        "symbol": symbol,
        "apikey": llave,
    }
    respuesta = requests.get(API_URL, params=params, timeout=60)

    if respuesta.status_code == 401:
        raise PermissionError("La llave no fue aceptada (401).")
    if respuesta.status_code == 400:
        raise ValueError("Petición mal hecha (400). Revisa los parámetros.")
    if respuesta.status_code == 429:
        raise PermissionError("Límite de peticiones excedido (429). Espera un momento.")
    respuesta.raise_for_status()

    # Un 200 no garantiza JSON: el servidor puede contestar otra cosa.
    tipo = respuesta.headers.get("Content-Type") or ""
    if "json" not in tipo:
        raise ValueError(f"El servidor no devolvió JSON sino {tipo}.")

    datos_json = respuesta.json()
    if "Note" in datos_json:
        raise PermissionError("Límite de peticiones de Alpha Vantage: " + str(datos_json["Note"]))
    if "Error Message" in datos_json:
        raise ValueError("Alpha Vantage devolvió un error: " + str(datos_json["Error Message"]))
    if "Weekly Time Series" not in datos_json:
        raise ValueError("La respuesta no trae 'Weekly Time Series'.")

    series = datos_json["Weekly Time Series"]
    filas = []
    for fecha, v in series.items():
        filas.append(
            {
                "fecha": fecha,
                "apertura": float(v["1. open"]),
                "maximo": float(v["2. high"]),
                "minimo": float(v["3. low"]),
                "cierre": float(v["4. close"]),
                "volumen": float(v["5. volume"]),
            }
        )
    df = pd.DataFrame(filas)
    df["fecha"] = pd.to_datetime(df["fecha"])
    return df


def preparar(df):
    df = df.sort_values("fecha").reset_index(drop=True)
    df["rango_semanal"] = df["maximo"] - df["minimo"]
    df["variacion_semanal_pct"] = df["cierre"].pct_change() * 100
    df["anio"] = df["fecha"].dt.year
    return df


# ─── Datos: siempre en vivo con la llave ───────────────────────────────
if not LLAVE:
    st.error(
        "Falta la llave de Alpha Vantage. Consigue tu llave gratis en "
        "https://www.alphavantage.co/support/#api-key y ponla en "
        "`.streamlit/secrets.toml` como `alphavantage_key` (en tu equipo) o en "
        "la sección Secrets de la app (en Streamlit Cloud). La llave nunca va "
        "en el código ni en el repositorio."
    )
    st.stop()

if len(LLAVE) != 16:
    st.error(
        f"La llave tiene {len(LLAVE)} caracteres y debería tener 16. "
        "Revisa que esté completa y sin comillas."
    )
    st.stop()

try:
    datos = preparar(consultar(llave=LLAVE))
except Exception as e:
    st.error(f"No se pudo consultar Alpha Vantage ({e}). Revisa la llave y tu conexión.")
    st.stop()

origen = "Alpha Vantage en vivo (TIME_SERIES_WEEKLY, AAPL)"

# ─── Filtros y ficha de la API ─────────────────────────────────────────
st.title("Apple (AAPL): precios semanales · Alpha Vantage")
st.caption(
    "Evaluación · Tablero publicado con tu propia API · "
    "Herramientas de Visualización · Unidad III"
)
st.caption(f"Fuente: {origen}")

st.sidebar.header("Filtros")
anios = sorted(datos["anio"].unique().tolist())
sel_anios = st.sidebar.multiselect("Años", anios, default=anios)
if not sel_anios:
    st.warning("Elige al menos un año en el menú de la izquierda.")
    st.stop()

fecha_min = datos["fecha"].min().date()
fecha_max = datos["fecha"].max().date()
rango = st.sidebar.date_input(
    "Rango de fechas", value=(fecha_min, fecha_max),
    min_value=fecha_min, max_value=fecha_max,
)
if isinstance(rango, (list, tuple)) and len(rango) == 2:
    inicio, fin = pd.to_datetime(rango[0]), pd.to_datetime(rango[1])
else:
    inicio, fin = pd.to_datetime(fecha_min), pd.to_datetime(fecha_max)

df = datos[
    datos["anio"].isin(sel_anios)
    & (datos["fecha"] >= inicio)
    & (datos["fecha"] <= fin)
].copy()

if len(df) < 2:
    st.warning(
        "No hay datos en el rango elegido. Elige al menos dos semanas "
        "con los filtros de la izquierda."
    )
    st.stop()

st.caption(
    f"Mostrando {len(df)} de {len(datos)} semanas "
    f"({df['fecha'].min().date()} a {df['fecha'].max().date()})."
)

st.sidebar.header("La API")
st.sidebar.markdown(
    "- **API:** Alpha Vantage\n"
    "- **Función:** TIME_SERIES_WEEKLY\n"
    "- **Símbolo:** AAPL (Apple)\n"
    "- **Registros:** "
    f"{len(df)} semanas seleccionadas de {len(datos)} en total\n"
    "- **Rango:** "
    f"{df['fecha'].min().date()} a {df['fecha'].max().date()}\n"
    "- **Límite gratis:** 25 peticiones/día, 5/min"
)

ultimo = df.iloc[-1]
anterior = df.iloc[-2] if len(df) > 1 else None
variacion = (
    (ultimo["cierre"] / anterior["cierre"] - 1) * 100 if anterior is not None else 0.0
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Último cierre (USD)", f"${ultimo['cierre']:.2f}")
col2.metric("Variación última semana", f"{variacion:+.2f}%")
col3.metric("Volumen semanal promedio", f"{df['volumen'].mean():,.0f} acciones")
col4.metric("Rango semanal mediano (USD)", f"${df['rango_semanal'].median():.2f}")

primer_cierre = df.iloc[0]["cierre"]
ultimo_cierre = df.iloc[-1]["cierre"]
cambio_total = (ultimo_cierre / primer_cierre - 1) * 100

# ─── Gráfica 1 · Evolución ─────────────────────────────────────────────
st.subheader(
    f"El cierre semanal de Apple subió {cambio_total:+.0f}% entre "
    f"{df['fecha'].min().year} y {df['fecha'].max().year}"
)
fig1, ax1 = plt.subplots(figsize=(10, 4))
ax1.plot(df["fecha"], df["cierre"], color=AZUL, linewidth=1.5)
ax1.set_xlabel("Fecha")
ax1.set_ylabel("Cierre (USD)")
ax1.grid(True, color=GRIS, alpha=0.5)
st.pyplot(fig1)
st.caption(
    "Pregunta: ¿cómo cambió el precio de cierre semanal de Apple y su tendencia? "
    f"Lectura: el cierre pasó de ${primer_cierre:.2f} a ${ultimo_cierre:.2f}, "
    "con caídas marcadas en 2022."
)

# ─── Gráfica 2 · Distribución ──────────────────────────────────────────
mediana_rango = df["rango_semanal"].median()
st.subheader(f"La mayoría de las semanas Apple se movió menos de ${mediana_rango:.0f}")
fig2, ax2 = plt.subplots(figsize=(10, 4))
ax2.hist(df["rango_semanal"], bins=25, color=AZUL, edgecolor="white")
ax2.axvline(mediana_rango, color=CUALI[0], linestyle="--", label=f"Mediana: ${mediana_rango:.2f}")
ax2.legend()
ax2.set_xlabel("Rango semanal, máximo − mínimo (USD)")
ax2.set_ylabel("Semanas")
ax2.grid(True, color=GRIS, alpha=0.5)
st.pyplot(fig2)
st.caption(
    "Pregunta: ¿cómo se reparten las variaciones semanales de precio? "
    "Lectura: el rango semanal típico se concentra cerca de la mediana; "
    "las semanas con rangos de más de $15 son pocas y coinciden con "
    "movimientos fuertes del mercado."
)

# ─── Gráfica 3 · Relación ──────────────────────────────────────────────
corr = df["rango_semanal"].corr(df["volumen"])
st.subheader("Las semanas de mayor movimiento también son las de mayor volumen")
fig3, ax3 = plt.subplots(figsize=(10, 4))
ax3.scatter(df["volumen"], df["rango_semanal"], color=CUALI[1], s=18, alpha=0.7)
ax3.set_xlabel("Volumen (acciones)")
ax3.set_ylabel("Rango semanal (USD)")
ax3.grid(True, color=GRIS, alpha=0.5)
st.pyplot(fig3)
st.caption(
    "Pregunta: ¿hay relación entre la amplitud de la variación semanal en "
    "dólares y el volumen operado? "
    f"Lectura: la correlación es {corr:.2f}, una relación positiva débil: "
    "a mayor volumen, el rango semanal tiende a ser mayor; las semanas "
    "tranquilas operan poco volumen."
)

# ─── Gráfica 4 · Comparación ───────────────────────────────────────────
comp = df[df["anio"].between(2022, 2025)].groupby("anio")["volumen"].mean()
if len(comp) == 0:
    st.info("No hay datos entre 2022 y 2025 en el rango elegido.")
else:
    anio_max = comp.idxmax()
    anio_min = comp.idxmin()
    st.subheader(
        f"El volumen semanal promedio fue mayor en {anio_max} y menor en {anio_min}"
    )
    fig4, ax4 = plt.subplots(figsize=(10, 4))
    ax4.bar(comp.index.astype(str), comp.values, color=CUALI)
    ax4.set_xlabel("Año")
    ax4.set_ylabel("Volumen semanal promedio (acciones)")
    ax4.grid(True, color=GRIS, alpha=0.5, axis="y")
    st.pyplot(fig4)
    st.caption(
        "Pregunta: ¿en qué año entre 2022 y 2025 se registró el mayor y menor "
        f"volumen semanal promedio? Lectura: el mayor fue {anio_max} "
        f"({comp.max():,.0f} acciones) y el menor {anio_min} ({comp.min():,.0f})."
    )

# ─── Tabla de datos ────────────────────────────────────────────────────
with st.expander("Ver la tabla de datos"):
    st.dataframe(df, width="stretch")
    st.download_button(
        "Descargar los datos filtrados (CSV)",
        df.to_csv(index=False).encode("utf-8"),
        file_name="aapl_semanal_filtrado.csv",
        mime="text/csv",
    )

st.caption(
    "Tablero Evaluación · API: Alpha Vantage, TIME_SERIES_WEEKLY, AAPL · "
    "Repositorio: https://github.com/alexanderbandapm01-ops/HerramientasVisualizacionAlex"
)
