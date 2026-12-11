# Indicadores de Panamá

Análisis reproducible de Panamá y cuatro países vecinos con datos del Banco Mundial:
descarga, procesamiento local, tablero interactivo y un informe por consola con los
hallazgos calculados a partir de los datos, no de estimaciones a ojo.

Lo armé porque casi todo el análisis económico de la región se publica en PDF y en
gráficos que no se pueden reproducir. Acá los números salen de correr el código.

## Probarlo en tres comandos

```bash
make venv          # crea entorno e instala dependencias
make datos         # descarga 9 indicadores (con caché en data/crudo)
make dashboard     # tablero en http://localhost:8511
```

Para el informe por consola: `make informe`.

## Qué hay dentro

```
src/fuente.py        descarga la API del Banco Mundial y cachea en disco
src/transformar.py   tablas larga y ancha, guardadas en data/procesado
src/analisis.py      CAGR, promedios por década, brechas y correlaciones
app/dashboard.py     tablero Streamlit con 4 vistas
scripts/informe.py   informe en texto con los números calculados
tests/               15 pruebas sobre fixtures, sin tocar la red
```

```mermaid
flowchart LR
    A[API Banco Mundial] -->|urllib + caché JSON| B[data/crudo]
    B --> C[tabla larga]
    C --> D[tabla ancha PAN]
    C --> E[brechas por país]
    D --> F[informe consola]
    C --> G[tablero Streamlit]
```

## Hallazgos que salen de este código

| Indicador | Valor |
|---|---|
| PIB per cápita promedio 1990s | 3.357 USD |
| PIB per cápita promedio 2020s | 17.321 USD |
| Crecimiento compuesto 1990-2025 | 5,95 % anual |
| Años con crecimiento sobre su media | 17 de 36 |
| Crecimiento del PIB vs variación del desempleo | correlación −0,74 (34 pares de años) |
| Internet vs PIB per cápita | correlación 0,97 |
| Panamá 2025 vs mediana de pares (PIB per cápita) | +78,9 % |
| Panamá 2024 vs mediana de pares (internet) | −8,3 % |

El último dato es el más interesante para discutir: el país está en el tope regional en
ingreso por habitante y por debajo de la mediana en penetración de internet.

## Decisiones

- **Caché en disco en vez de llamar la API cada vez.** El Banco Mundial publica una vez al
  año y revisa series hacia atrás; con la caché el análisis es reproducible y el tablero
  abre sin depender de la red.
- **Tabla larga como fuente y ancha solo para la vista.** Agregar un país o un indicador no
  rompe nada: se agrega al diccionario de `src/fuente.py`.
- **Cada indicador usa su propio último año con dato.** Internet se publica con más retraso
  que el PIB per cápita; forzar un año común dejaría la comparación vacía.
- **Nada de datos inventados.** Si una serie no tiene valor para un año, el código lo dice
  ("sin datos para ese año") en vez de rellenarlo.

## Limitaciones

- El Banco Mundial es una fuente agregada: sirve para tendencias, no para política pública
  fina ni para cifras oficiales del INEC.
- La comparación de desempleo mezcla metodologías distintas entre países; la brecha es
  orientativa.
- Los datos de 2025 y 2024 son preliminares y suelen revisarse al año siguiente.

## Autor

Jose Reimondez — GB Automations (Panamá)

Licencia MIT.
