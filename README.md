# Dashboard Interactivo: Análisis de Rotación de Personal (IBM HR Analytics)

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://dashboard-rotacion-ibm-hr-13.streamlit.app/)

**Enlace al dashboard publicado:** [Abrir aplicación en Streamlit Community Cloud](https://dashboard-rotacion-ibm-hr-13.streamlit.app/)

## Descripción del Proyecto

Este proyecto transforma el Análisis Exploratorio de Datos (EDA) desarrollado sobre el conjunto **IBM HR Analytics Employee Attrition & Performance** en una aplicación web interactiva construida con Python y Streamlit. El objetivo principal es comunicar los patrones asociados a la deserción laboral (*Attrition*) a una audiencia no técnica —como directivos o gerentes de Talento Humano— mediante indicadores dinámicos, visualizaciones claras y narrativa ejecutiva accesible.

El conjunto de datos reúne información demográfica, salarial, de carga laboral y trayectoria de 1.470 colaboradores distribuidos en distintas áreas y cargos de la organización. Analizar esta información de forma interactiva permite identificar qué segmentos presentan mayor vulnerabilidad de salida, evaluar brechas salariales y respaldar decisiones de retención de talento basadas en evidencia.

## Vista Previa del Dashboard

![Captura del Dashboard funcionando](dashboard_preview.png)

## Hallazgos Principales del EDA

* **Tasa general de deserción:** El 16,1 % de la plantilla (237 de 1.470 colaboradores) registró salida de la organización, frente al 83,9 % (1.233 personas) que permaneció activa.
* **Brecha salarial consistente:** Quienes renunciaron percibían un ingreso mensual promedio de $4.787 USD frente a $6.833 USD de quienes permanecieron, diferencia confirmada mediante prueba *t* de Welch (*p* < 0,001).
* **Impacto de las horas extra:** El 53,6 % de los colaboradores que abandonaron la empresa trabajaban horas extra, en comparación con el 23,4 % entre quienes continuaron.
* **Cargos operativos y perfiles jóvenes en riesgo:** La mayor rotación se concentra en empleados jóvenes con menos de 10 años de experiencia y en roles comerciales de entrada como *Sales Representative* (39,8 % de deserción).

## Instrucciones de Instalación y Ejecución Local

1. Clonar o descargar este repositorio en su equipo local:
   ```bash
   git clone [https://github.com/valvarez1381-beep/dashboard-rotacion-ibm-hr.git](https://github.com/valvarez1381-beep/dashboard-rotacion-ibm-hr.git)
   cd dashboard-rotacion-ibm-hr
