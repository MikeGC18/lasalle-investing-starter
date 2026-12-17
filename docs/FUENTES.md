# Investigación y comparación de fuentes de datos

## 1. Fuente utilizada en el proyecto: Yahoo Finance

La fuente utilizada para construir el Data Lake de RA1 es Yahoo Finance, mediante su endpoint de gráficos históricos.

Se ha utilizado para descargar los precios diarios de los siguientes instrumentos:

| Instrumento | Ticker | Mercado | Moneda |
|---|---|---|---|
| Tesla | TSLA | NASDAQ | USD |
| Xiaomi | 1810.HK | Hong Kong | HKD |
| Apple | AAPL | NASDAQ | USD |

La descarga utilizada corresponde al periodo comprendido entre el 1 de abril y el 22 de octubre de 2026.

Los datos originales se conservan en `lake/raw/yahoo/`, junto con un manifiesto que registra la procedencia, la fecha de descarga y el hash SHA-256 de los ficheros.

**Limitaciones:** Yahoo Finance no ofrece una API oficial pública de datos financieros con las mismas garantías que un proveedor comercial. La disponibilidad y las condiciones de acceso pueden cambiar.

## 2. Fuentes alternativas investigadas

### 2.1 Alpha Vantage

Documentación oficial: https://www.alphavantage.co/documentation/

Alpha Vantage ofrece servicios de datos financieros mediante API. Su documentación describe el endpoint `TIME_SERIES_DAILY`, que proporciona series temporales diarias con información OHLCV (apertura, máximo, mínimo, cierre y volumen).

Características documentadas:

- Datos diarios, semanales, mensuales e intradiarios.
- Histórico de más de 25 años en los productos correspondientes.
- Necesidad de una API key.
- El modo `compact` devuelve las últimas 100 observaciones.
- El acceso al histórico completo mediante `outputsize=full` está sujeto a planes premium.

También dispone de `SYMBOL_SEARCH` para buscar instrumentos por nombre o símbolo.

**Limitaciones para este proyecto:** la documentación general no demuestra por sí sola que los tres símbolos TSLA, AAPL y 1810.HK estén disponibles con el histórico y las condiciones necesarias. Esa cobertura debe comprobarse mediante consultas reales.

### 2.2 Financial Modeling Prep (FMP)

Documentación oficial: https://site.financialmodelingprep.com/developer/docs

Financial Modeling Prep proporciona datos financieros mediante API.

Entre sus funcionalidades documentadas se encuentran:

- Búsqueda de símbolos.
- Datos históricos diarios de precios.
- Información OHLCV.
- Acceso mediante API key.
- Diferentes endpoints y condiciones según el plan contratado.

**Limitaciones para este proyecto:** la disponibilidad de los endpoints y el histórico depende del plan. No se debe asumir que todos los símbolos o periodos están disponibles sin comprobarlos.

La cobertura de TSLA, AAPL y 1810.HK debe verificarse individualmente.

## 3. Comparación de proveedores

| Criterio | Yahoo Finance | Alpha Vantage | FMP |
|---|---|---|---|
| Datos diarios | Sí, utilizados | Documentados | Documentados |
| Datos OHLCV | Disponibles | Sí | Sí |
| Acceso mediante API | Endpoint utilizado | API key | API key |
| Histórico | Según disponibilidad | Más de 25 años en productos correspondientes | Según endpoint y plan |
| Límites de uso | Dependientes del acceso | Dependientes del plan | Dependientes del plan |
| Uso en este proyecto | Fuente utilizada | Alternativa investigada | Alternativa investigada |

## 4. Justificación de la elección

Se mantiene Yahoo Finance como fuente de datos del proyecto porque ya permite obtener los históricos diarios de los tres instrumentos seleccionados y ha permitido construir el snapshot RAW utilizado por el ETL.

Alpha Vantage y Financial Modeling Prep se han investigado como alternativas porque ofrecen APIs financieras con datos históricos diarios y campos comparables.

No se sustituyen los datos originales por estas fuentes alternativas. La comparación permite estudiar otras opciones sin perder la trazabilidad ni modificar el snapshot utilizado en el procesamiento.

La elección definitiva de un proveedor alternativo requeriría comprobar:

1. Disponibilidad de TSLA, AAPL y 1810.HK.
2. Cobertura histórica del periodo requerido.
3. Frecuencia y campos disponibles.
4. Límites y condiciones del plan.
5. Posibilidad de reproducir las descargas.

## 5. Evidencias y comprobaciones pendientes

Para completar la comparación empírica se deben conservar muestras o capturas de consultas reales a Alpha Vantage y FMP, indicando para cada símbolo:

- Si la consulta devuelve datos.
- El periodo histórico disponible.
- La frecuencia de los registros.
- Los campos devueltos.
- Los límites o restricciones aplicables.

No se considera demostrada la cobertura de un símbolo por el mero hecho de que aparezca en la documentación general del proveedor.

## 6. Referencias

- Yahoo Finance: https://finance.yahoo.com/
- Alpha Vantage: https://www.alphavantage.co/documentation/
- Financial Modeling Prep: https://site.financialmodelingprep.com/developer/docs
