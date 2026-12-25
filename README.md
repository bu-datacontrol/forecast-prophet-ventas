# Forecast de ventas con Prophet: de la serie diaria a la decisión mensual

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/bu-datacontrol/forecast-prophet-ventas/blob/main/forecast_prophet_diario_a_mensual.ipynb)

Proyecto de forecasting orientado a **control de gestión**: con 5 años de ventas diarias, se proyecta el próximo trimestre, se entregan escenarios en el nivel **mensual** (el que usan presupuesto y abastecimiento) y se responde una pregunta concreta de negocio: **¿qué probabilidad hay de cumplir la meta de venta de enero?**

> Datos sintéticos, generados para simular un negocio con crecimiento y estacionalidad. Los resultados ilustran el método; no describen a una empresa real. El CSV no se incluye en el repositorio; el tablero muestra la serie diaria.

### ▶ [Abrir el tablero interactivo](https://bu-datacontrol.github.io/forecast-prophet-ventas/)

Elige el mes, escribe una meta y ve al instante su probabilidad de cumplimiento, la curva de riesgo y la meta que se cumple con el nivel de confianza que pida la gerencia. Incluye el forecast diario con feriados, la validación contra los modelos base y los patrones de venta.

![Tablero de metas y escenarios](images/06_tablero_metas.png)

![Tendencia de ventas](images/00_tendencia_ventas.png)

## Resultados principales

| | |
|---|---|
| **Error de forecast (backtesting, 47 meses)** | MAPE mensual de **1,5%** |
| **Forecast ene–mar 2025** | ~16.000 / ~15.300 / ~17.500 unidades (rango P10–P90 ≈ ±2,3%) |
| **Meta de enero (19.000 u)** | Probabilidad de cumplimiento prácticamente nula: está ~19% sobre la venta esperada |
| **Meta con 80% de probabilidad** | ~15.800 unidades |

Con un modelo así, la discusión de metas parte de lo que la dinámica histórica permite. Una meta de 19.000 exige una palanca adicional (promoción, canal, precio) que hay que planificar y modelar de forma explícita.

## Decisión clave: la hipótesis inicial no resistió la evidencia

La primera versión usó estacionalidad **multiplicativa**, el supuesto habitual en series que crecen. Al medirla, la amplitud del ciclo anual resultó **estable en unidades** (65–71 u/día) mientras el nivel se triplicaba, que es el patrón de una estacionalidad **aditiva**. El backtesting confirmó el cambio:

| Modelo | RMSE mensual | MAPE % | Sesgo % |
|---|---:|---:|---:|
| **Prophet aditivo (elegido)** | **163** | **1,46** | 0,08 |
| Prophet multiplicativo (hipótesis inicial) | 865 | 7,37 | −0,11 |
| Naïve al corte (misma información y horizonte) | 1.118 | 9,87 | 3,76 |
| Naïve mes anterior (con ventaja de información) | 748 | 5,75 | 1,82 |
| Naïve estacional (mismo mes, año anterior) | 2.435 | 25,12 | 23,31 |

![Serie natural vs logaritmo](images/02_serie_natural_vs_log.png)

![Validación](images/03_validacion_backtesting.png)

## De forecast a decisión

La incertidumbre no se fija a mano (por ejemplo, ±10%): se **calibra con el error real del backtesting**, y los escenarios son percentiles de esa distribución (P10 conservador, P50 base, P90 agresivo).

![Escenarios](images/04_escenarios_mensuales.png)

![Curva de riesgo de la meta](images/05_curva_riesgo_meta.png)

## Método

1. **Preparación:** consolidación diaria, calendario continuo y controles de negativos, nulos, ceros y frecuencia.
2. **Análisis exploratorio:** patrón semanal, mensual e interanual, y mapa de calor día × mes.
3. **Diagnóstico aditivo vs multiplicativo:** amplitud del ciclo en unidades y en %.
4. **Outliers relativos al nivel local:** z robusto con mediana y MAD móviles. Un umbral global habría recortado las ventas recientes, que son legítimamente altas por el crecimiento.
5. **Modelo Prophet** con estacionalidad anual y semanal y feriados de Chile (`holidays`).
6. **Backtesting sin solapamiento:** cortes cada 90 días con horizonte de 90 días, de modo que cada día se pronostica una sola vez y la suma mensual no duplica días. Se evalúa solo en meses completos.
7. **Comparación con modelos base**, incluido uno con exactamente la misma información que el modelo.
8. **Escenarios probabilísticos y probabilidad de meta**, con un control de cobertura del rango P10–P90.
9. **Exportación** de escenarios y metadata del modelo a CSV para Power BI.

## Limitaciones

- Datos sintéticos muy regulares: el error tan bajo refleja eso. Con datos reales hay que esperar errores mayores y bandas más anchas.
- La incertidumbre asume errores normales, calibrados con 47 meses. La cobertura P10–P90 (81%) se midió sobre esos mismos meses, así que es un control de consistencia y no una prueba independiente.
- Sin variables explicativas (precio, promociones, marketing). El siguiente paso es agregarlas como regresores o comparar contra SARIMAX con variables exógenas.

## Cómo ejecutarlo

**En Colab:** botón *Open in Colab* → subir el CSV a `data/` (o ajustar `DATA_PATH` en la celda de parámetros) → *Entorno de ejecución → Ejecutar todas*. En Colab los gráficos de Plotly son interactivos.

**En local:**
```bash
pip install -r requirements.txt
jupyter notebook forecast_prophet_diario_a_mensual.ipynb
```
El CSV esperado tiene dos columnas: `fecha` (YYYY-MM-DD) y `ventas`.

## Estructura

```
├── forecast_prophet_diario_a_mensual.ipynb   # notebook ejecutado, con resultados
├── images/                                   # gráficos usados en este README
├── requirements.txt
└── data/                                     # no versionado (.gitignore)
```

**Stack:** Python · Prophet · pandas · NumPy · SciPy · Matplotlib · Seaborn · Plotly

## Tablero interactivo

`index.html` es un solo archivo, sin librerías externas. Se regenera en dos pasos: la sección 12 del notebook exporta `dashboard/datos_modelo.json` y luego:

```bash
python dashboard/build_dashboard.py
```

| Pestaña | Qué muestra |
|---|---|
| Metas y escenarios | Meta editable por mes con su probabilidad, distribución de la venta, curva de riesgo (clic para fijar la meta), meta según el nivel de confianza y escenarios P10/P50/P90 |
| Forecast diario | Últimos 180 días y 90 días proyectados con el intervalo de Prophet, feriados de Chile y outliers tratados |
| Validación | Backtesting mensual de Prophet aditivo, multiplicativo y naïve; error mes a mes y métricas con la calibración del rango P10–P90 |
| Patrones de venta | Venta por día de la semana, estacionalidad anual por año y mapa de calor día × mes |

El generador verifica que los escenarios y la meta con 80 % de probabilidad coinciden con los del notebook.
