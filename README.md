# Tablero Alpha Vantage · Apple (AAPL), precios semanales

**Materia:** Herramientas de Visualización — Unidad III

**Profesor:** Jairo Pacindo Piña

**Estudiante:** Marco Alexander Banda Pérez — Matrícula: 125054766

**Evaluación:** tablero publicado con tu propia API

**Base:** [BOWadapter/HerramientasVisualizacion](https://github.com/BOWadapter/HerramientasVisualizacion) (repositorio del docente)

**App publicada:** https://cxem9nzrhwjcbalkgkdgyj.streamlit.app/

## Qué muestra el tablero

Precios semanales de Apple (AAPL) consultados en vivo a la API de Alpha
Vantage (`TIME_SERIES_WEEKLY`). Arriba, cuatro indicadores: último cierre,
variación de la última semana, volumen semanal promedio y rango semanal
mediano. Abajo, cuatro gráficas:

1. **Evolución:** el cierre semanal subió entre el primer y el último año del rango elegido.
2. **Distribución:** la mayoría de las semanas Apple se movió menos que el rango mediano.
3. **Relación:** las semanas de mayor movimiento también son las de mayor volumen.
4. **Comparación:** el volumen semanal promedio fue mayor en un año y menor en otro, entre 2022 y 2025.

Los dos filtros de la barra lateral — años y rango de fechas — cambian de
verdad todo lo que se muestra: indicadores, gráficas y tabla. La consulta a
la API va con `@st.cache_data` para no gastar el límite gratis (25
peticiones por día, 5 por minuto). Si falta la llave, si la API responde mal
o si no hay datos en el rango elegido, el tablero muestra un mensaje claro y
se detiene.

## La API

- **Proveedor:** Alpha Vantage, función `TIME_SERIES_WEEKLY`, símbolo `AAPL`.
- **Formato:** JSON. La respuesta trae 1,412 semanas (1999–2026); después de
  limpiar quedan fecha, apertura, máximo, mínimo, cierre y volumen.
- **Llave:** gratis y al momento, en
  https://www.alphavantage.co/support/#api-key. No pide tarjeta.

## Cómo correrlo en tu equipo

```bash
pip install -r requirements.txt
streamlit run dashboard_alphavantage.py
```

Crea la carpeta `.streamlit` junto a `dashboard_alphavantage.py` y dentro
un archivo `secrets.toml` con una sola línea:

```toml
alphavantage_key = "pega-aqui-tu-llave"
```

Copia el ejemplo de `secrets.toml.ejemplo` y cambia el valor.
**El archivo `secrets.toml` nunca se sube al repositorio** (está en
`.gitignore`). La llave tampoco va en el código, ni en capturas.

## Cómo publicarlo en Streamlit Cloud

1. En [Streamlit Cloud](https://share.streamlit.io/), crea una app nueva
   desde este repositorio, con archivo principal
   `dashboard_alphavantage.py`.
2. En la app, en Secrets, pega la misma línea:
   `alphavantage_key = "pega-aqui-tu-llave"`
3. Despliega. La página pública es la app de Streamlit, no GitHub Pages:
   GitHub solo guarda el código.

## Archivos

- `dashboard_alphavantage.py` — el tablero de la evaluación.
- `requirements.txt` — streamlit, requests, pandas, matplotlib, seaborn.
- `secrets.toml.ejemplo` — ejemplo del archivo de secretos (sin el valor).
- `.streamlit/secrets.toml.example` — el mismo ejemplo dentro de `.streamlit`.
- `.gitignore` — excluye `secrets.toml`, `venv/`, `__pycache__/` y `*.csv`.

El repositorio también conserva los archivos de la ED.03.02 (el tablero del
SIE de Banxico: `dashboard_banxico.py`, `datos_sie_SF43718.csv` y
`reporte_ED0302.tex`), una actividad anterior ya entregada. La API de esta
evaluación es Alpha Vantage, no Banxico.
