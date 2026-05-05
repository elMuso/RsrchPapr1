# Auditoria de Integridad Algoritmica: Redaccion Cientifica en Bolivia (2018-2026)

Este repositorio contiene el corpus de datos, los algoritmos de analisis y los resultados graficos derivados de la investigacion sobre el impacto de la IA generativa en las revistas cientificas bolivianas Orbis Tertius (UPAL), Punto Cero (UCB) y Busqueda (UMSS).

## Objetivo del Repositorio
El proposito de esta publicacion es la transparencia de datos. Debido a la naturaleza del estudio, que identifica patrones de homogeneizacion y alucinaciones bibliograficas, se ponen a disposicion las herramientas y los datos crudos para respaldar los hallazgos presentados en el articulo.

## Datos no incluidos

Debido a limitaciones y potenciales conflictos, no se incluyeron los archivos .json ni los archivos .md que se usaron de el corpus. 

## Contenido del Repositorio

### 1. Datos Crudos y Procesados
*   auditorias: Archivos de texto (.txt) que contienen el registro manual de la revision bibliografica y la deteccion de trends y bibliografica.

### 2. Analisis Estadistico y Graficos
*   graficos: Mas de 50 visualizaciones en formato .png  en REPORTES_DE_EVIDENCIA_IA que incluyen diagramas de dispersion, series temporales de TTR, evolucion de la desviacion estandar (STD) y comparativas interinstitucionales.

### 3. Codigo Fuente
*   archivos .py: convert.py convierte archivos .md a .json con semicatalogacion, luego se usa index.html en manual_tag para editar/modificar la catalogacion. una vez modificada analyze.py se encarga de generar DATA.json que luego es alimentada a display.py para generar los graficos y reportes escritos. trend.py usa DATA.json para analizar los cambios de tendencia en palabras, ia_detectors se uso para la verificacion de herramientas de terceros y checker.py se uso para seleccion aleatoria de bibliografia.
*   Nota: El codigo se entrega "tal cual" (as is). Es codigo funcional utilizado para fines de investigacion personal y no esta optimizado para produccion o replicacion automatica sin ajustes previos en las rutas de directorio. o setup de enviroment.

## Metricas Incluidas
El analisis se centra en las siguientes variables:
- TTR (Type-Token Ratio): Indicador de riqueza lexica.
- STD_len: Variabilidad en la longitud de las oraciones (ritmo sintactico).
- AVG_sent: Longitud media de oraciones.
- IA_Score: Resultados de contraste con detectores comerciales.
- Marcadores de IA: Frecuencia de terminos especificos identificados como tendencias post-2022.

## Nota Legal y Etica
El contenido de los textos analizados es propiedad de sus respectivos autores y de las instituciones editoriales mencionadas. No se otorga permiso para uso comercial de los corpus de texto incluidos. Ni de los resultados.