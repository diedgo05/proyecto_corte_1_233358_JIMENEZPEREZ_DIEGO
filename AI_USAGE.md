# AI_USAGE.md — Declaración de Uso de IA

## Herramientas usadas

- Claude (Anthropic)

---

## Tabla de componentes

| Componente | Generado con IA | Realizado por el estudiante |
|---|---|---|
| Estructura del proyecto y carpetas | ✅ | — |
| CSS completo del frontend | ✅ | — |
| HTML de las 4 páginas (layout y estructura) | ✅ | — |
| JS del frontend (api.js, dashboard.js, etc.) | ✅ | — |
| Routers FastAPI (health, metrics, olap, etc.) | ✅ | — |
| Script `build_warehouse.py` (código base) | ✅ | — |
| README.md (estructura base) | ✅ | — |
| Diseño del esquema estrella sobre Telco | — | ✅ |
| Decisión de grain (por cliente, no por transacción) | — | ✅ |
| Justificación del dataset Telco para regresión y clasificación | — | ✅ |
| Selección de variables objetivo (Churn y TotalCharges) | — | ✅ |
| Decisión de eliminar NaN en lugar de imputar (tenure=0) | — | ✅ |
| Elección de modelos de clasificación y por qué | — | ✅ |
| Justificación de usar AUC/F1 en lugar de accuracy | — | ✅ |
| Elección de StratifiedKFold por el desbalance | — | ✅ |
| Análisis de resultados (qué modelo ganó y por qué) | — | ✅ |
| Diseño de las 4 consultas OLAP y qué preguntas responden | — | ✅ |
| Interpretación de coeficientes y métricas | — | ✅ |
| Insights del EDA reutilizados del proyecto anterior | — | ✅ |

---

## Qué generé con IA — detalle

### Backend
- Estructura de routers con FastAPI y separación por dominio
- Código de `warehouse.py` con las queries SQL de OLAP (adapté las queries del proyecto de DW anterior)
- Pipeline de serialización/deserialización con `joblib`
- Configuración de CORS middleware

### Frontend
- Layout con sidebar + topbar + content (CSS desde cero)
- Código de Chart.js para las gráficas del dashboard
- Formularios HTML con todos los campos del dataset

### Scripts
- Lógica de construcción del warehouse con DuckDB desde Python
- Estructura del `train.py` con los 4 modelos de clasificación y 3 de regresión

---

## Qué hice yo — detalle

### Diseño de datos
- Identifiqué que el grain del warehouse debe ser **por cliente** (snapshot), no por transacción como el DW anterior de ventas. Eso cambia todo el esquema.
- Decidí separar las dimensiones en demografía, contrato y servicios porque eso permite las consultas OLAP más útiles para el negocio de telecomunicaciones (¿qué tipo de contrato tiene más churn? ¿qué servicios están asociados a cancelación?).

### Machine Learning
- Elegí los 4 modelos para clasificación justificando por qué Naive Bayes era el que probablemente iba a fallar (correlación entre variables — viola el supuesto de independencia).
- Decidí usar F1 y AUC como métricas principales porque en el EDA identifiqué el desbalance 73/27. Eso no se delegó a la IA — es una decisión que tengo que poder defender en la oral.
- Elegí StratifiedKFold específicamente por el desbalance, no KFold normal.
- Para regresión, incluí Random Forest aunque en la Actividad 05 no se permitía — el proyecto final no tiene esa restricción y es el modelo más fuerte para comparar.

### Análisis y decisiones de limpieza
- La decisión de eliminar los 11 NaN de TotalCharges (en lugar de imputar) viene del análisis del EDA previo: esos NaN corresponden exactamente a tenure=0, no son datos faltantes aleatorios — son clientes sin historial de cobro. Imputar con la media no tendría sentido de negocio.

---

## Qué NO sé explicar completamente de lo que generó la IA

- El parámetro `handle_unknown='ignore'` en OneHotEncoder — sé que sirve para que no truene si llega una categoría nueva en predicción, pero no sé exactamente cómo la trata internamente (si la pone en cero o la ignora de otra forma).
- Por qué `sparse_output=False` es necesario en `OneHotEncoder` cuando se usa dentro de un `ColumnTransformer` — sé que tiene que ver con matrices dispersas vs. densas pero no domino cuándo DuckDB o sklearn necesitan una u otra.
- La diferencia exacta entre `fit_transform` y `fit` + `transform` en el contexto del pipeline — sé que el pipeline los separa correctamente pero no conozco el flujo interno paso a paso.
