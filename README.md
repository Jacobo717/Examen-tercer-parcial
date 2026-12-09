# CryptoScope · Tablero de CoinGecko

Dashboard interactivo de criptomonedas con cuatro gráficas: distribución de capitalización, comparación de cambios por segmento, relación entre capitalización y volumen, y evolución histórica de Bitcoin.

## Ejecutar localmente

1. Instala Python 3.10 o posterior y las dependencias:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

2. Copia `secrets.toml.ejemplo` a `.streamlit/secrets.toml` y coloca tu llave Demo de CoinGecko en `mi_token`. También puedes definir `COINGECKO_API_KEY` como variable de entorno. No subas el secreto.
3. Inicia el tablero:

   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```

La consulta se cachea durante 15 minutos. Los filtros de segmento, búsqueda y fechas actualizan los indicadores y gráficas.

## Publicar en Streamlit Community Cloud

1. Publica este repositorio como público en GitHub.
2. En [Streamlit Community Cloud](https://share.streamlit.io/), crea una app con este repositorio, rama `main` y archivo `app.py`.
3. En **Settings → Secrets**, pega `mi_token = "TU_LLAVE_DEMO"` usando tu llave privada. El archivo `.streamlit/secrets.toml` está excluido de Git.
4. Abre la URL `.streamlit.app` desde una red externa para comprobar el acceso.

## Entregables

- `app.py`: dashboard de Streamlit.
- `practica12.py`: cliente CoinGecko, limpieza, caché HTTP y funciones de análisis.
- `secrets.toml.ejemplo`: formato de configuración sin credenciales.
- `reporte.pdf`: reporte de dos páginas con vista general e interpretación de las cuatro gráficas.

La llave de CoinGecko es personal: configúrala en Streamlit Cloud Secrets. Los archivos de datos descargados, resultados CSV, cachés y credenciales locales están ignorados por Git.
