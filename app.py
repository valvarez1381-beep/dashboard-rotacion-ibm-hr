import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

st.set_page_config(page_title="Dashboard Rotación de Personal - IBM HR", layout="wide")

@st.cache_data
def cargar_datos():
    try:
        datos = pd.read_csv("WA_Fn-UseC_-HR-Employee-Attrition.csv")
        columnas_req = ["JobRole", "MonthlyIncome", "TotalWorkingYears", "Attrition", "OverTime", "Department", "Age"]
        faltantes = [c for c in columnas_req if c not in datos.columns]
        if faltantes:
            raise ValueError(f"Faltan columnas requeridas en el dataset: {faltantes}")
        return datos
    except FileNotFoundError:
        st.error("No se encontró el archivo 'WA_Fn-UseC_-HR-Employee-Attrition.csv' en el directorio.")
        st.stop()

df = cargar_datos()

st.title("Análisis de Rotación de Personal en la Organización")
st.markdown("Herramienta interactiva para explorar factores asociados a la salida de colaboradores y apoyar decisiones de retención.")

# --- INDICADORES GLOBALES DE REFERENCIA ---
st.subheader("Panorama General de Toda la Organización")
g1, g2, g3 = st.columns(3)
g1.metric("Plantilla Total Analizada", f"{len(df):,} colaboradores")
g2.metric("Tasa Global de Rotación", f"{(df['Attrition'].eq('Yes').mean() * 100):.1f}%", f"{int(df['Attrition'].eq('Yes').sum())} salidas")
g3.metric("Tasa Global de Permanencia", f"{(df['Attrition'].eq('No').mean() * 100):.1f}%", f"{int(df['Attrition'].eq('No').sum())} activos")
st.divider()

# --- SIDEBAR: FILTROS INTERACTIVOS ---
with st.sidebar:
    st.header("Filtros de Exploración")
    roles_disponibles = sorted(df["JobRole"].unique())
    roles_sel = st.multiselect(
        "Selecciona uno o más cargos:",
        options=roles_disponibles,
        default=roles_disponibles
    )
    min_sal, max_sal = int(df["MonthlyIncome"].min()), int(df["MonthlyIncome"].max())
    rango_salario = st.slider(
        "Rango de ingreso mensual en dólares:",
        min_value=min_sal,
        max_value=max_sal,
        value=(min_sal, max_sal)
    )

df_filtrado = df[
    (df["JobRole"].isin(roles_sel)) &
    (df["MonthlyIncome"].between(rango_salario[0], rango_salario[1]))
].copy()

# --- SECCIÓN 1: EXPLORACIÓN DE DATOS ---
st.header("1. Exploración de Datos del Grupo Seleccionado")

if df_filtrado.empty:
    st.warning("No hay registros que coincidan con los filtros seleccionados. Ajusta los criterios en el panel lateral.")
    st.stop()

col1, col2, col3 = st.columns(3)
col1.metric("Empleados en el Grupo", f"{len(df_filtrado):,}")
col2.metric("Ingreso Mensual Promedio", f"${df_filtrado['MonthlyIncome'].mean():,.0f}")
col3.metric("Desviación Estándar Salarial", f"${df_filtrado['MonthlyIncome'].std():,.0f}")

st.dataframe(
    df_filtrado[["Age", "Department", "JobRole", "MonthlyIncome", "TotalWorkingYears", "OverTime", "Attrition"]],
    column_config={
        "Age": st.column_config.NumberColumn("Edad", format="%d años"),
        "Department": st.column_config.TextColumn("Departamento"),
        "JobRole": st.column_config.TextColumn("Cargo"),
        "MonthlyIncome": st.column_config.NumberColumn("Ingreso Mensual", format="$%,.0f"),
        "TotalWorkingYears": st.column_config.NumberColumn("Experiencia Total", format="%d años"),
        "OverTime": st.column_config.TextColumn("Horas Extra"),
        "Attrition": st.column_config.TextColumn("Deserción")
    },
    hide_index=True,
    use_container_width=True
)

# --- SECCIÓN 2: VISUALIZACIONES ---
st.header("2. Panorama Visual de la Rotación")
col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    st.subheader("Proporción de Permanencia vs. Renuncia")
    conteo_att = df_filtrado["Attrition"].value_counts()
    mapeo_etiquetas = {"No": "Permanece", "Yes": "Renuncia"}
    mapeo_colores = {"No": "#2E86AB", "Yes": "#D90429"}
    etiquetas = [mapeo_etiquetas[k] for k in conteo_att.index]
    colores = [mapeo_colores[k] for k in conteo_att.index]
    separacion = [0.06 if k == "Yes" else 0 for k in conteo_att.index]

    fig1, ax1 = plt.subplots(figsize=(6, 4.5))
    ax1.pie(
        conteo_att,
        labels=etiquetas,
        autopct="%1.1f%%",
        startangle=140,
        colors=colores,
        explode=separacion,
        textprops={"fontsize": 10, "weight": "bold"}
    )
    ax1.set_title("Distribución del Personal Filtrado", fontsize=12, weight="bold")
    st.pyplot(fig1)
    plt.close(fig1)

with col_graf2:
    st.subheader("Ingreso Promedio por Área y Estado")
    df_filtrado["Estado"] = df_filtrado["Attrition"].map({"No": "Permanece", "Yes": "Renuncia"})
    fig2, ax2 = plt.subplots(figsize=(6, 4.5))
    sns.barplot(
        data=df_filtrado,
        x="Department",
        y="MonthlyIncome",
        hue="Estado",
        palette={"Permanece": "#2E86AB", "Renuncia": "#D90429"},
        errorbar=None,
        ax=ax2
    )
    for container in ax2.containers:
        ax2.bar_label(container, fmt="$%.0f", padding=3, fontsize=9, weight="bold")
    ax2.set_title("Salario Mensual Promedio según Permanencia", fontsize=12, weight="bold")
    ax2.set_xlabel("Departamento")
    ax2.set_ylabel("Ingreso Mensual Promedio en USD")
    ax2.set_ylim(0, df_filtrado["MonthlyIncome"].max() * 1.18)
    ax2.legend(title="Situación Laboral")
    plt.xticks(rotation=15)
    plt.tight_layout()
    st.pyplot(fig2)
    plt.close(fig2)

st.subheader("Trayectoria Laboral e Ingreso Mensual")
fig3, ax3 = plt.subplots(figsize=(10, 4.5))
sns.scatterplot(
    data=df_filtrado,
    x="TotalWorkingYears",
    y="MonthlyIncome",
    hue="Attrition",
    palette={"No": "#2E86AB", "Yes": "#D90429"},
    alpha=0.75,
    s=55,
    ax=ax3
)
ax3.set_title("Experiencia Laboral vs. Ingreso Mensual", fontsize=12, weight="bold")
ax3.set_xlabel("Años Totales de Experiencia Laboral")
ax3.set_ylabel("Ingreso Mensual en USD")
handles, labels = ax3.get_legend_handles_labels()
ax3.legend(handles, ["Permanece" if l == "No" else "Renuncia" for l in labels], title="Situación")
plt.tight_layout()
st.pyplot(fig3)
plt.close(fig3)

# --- SECCIÓN 3: VALIDACIÓN ESTADÍSTICA ---
st.header("3. Validación Estadística de la Brecha Salarial")
ingresos_permanecen = df_filtrado[df_filtrado["Attrition"] == "No"]["MonthlyIncome"]
ingresos_renuncian = df_filtrado[df_filtrado["Attrition"] == "Yes"]["MonthlyIncome"]

if len(ingresos_permanecen) > 1 and len(ingresos_renuncian) > 1:
    t_stat, p_valor = stats.ttest_ind(ingresos_permanecen, ingresos_renuncian, equal_var=False)
    dif_promedios = ingresos_permanecen.mean() - ingresos_renuncian.mean()

    col_stat1, col_stat2 = st.columns(2)
    col_stat1.metric("Brecha Salarial Promedio", f"${dif_promedios:,.0f} USD")
    col_stat2.metric("Respaldo de los Datos", "Diferencia consistente" if p_valor < 0.05 else "Diferencia no concluyente")

    if p_valor < 0.05:
        st.success(
            f"En el grupo seleccionado, quienes renuncian ganan en promedio ${dif_promedios:,.0f} USD menos que quienes permanecen. "
            "Esta brecha salarial es marcada y consistente en los datos, por lo que va más allá de una simple variación casual "
            "y constituye una señal de alerta que merece revisarse junto con factores como la carga de horas extras y el nivel del cargo."
        )
    else:
        st.info(
            "En este subgrupo filtrado, la diferencia salarial observada entre quienes se quedan y quienes se van no es lo suficientemente marcada como para descartar que ocurra por variación normal de los datos."
        )
else:
    st.warning("Se requieren al menos 2 registros en cada grupo para comparar los promedios salariales.")

# --- SECCIÓN 4: NARRATIVA ANALÍTICA PARA AUDIENCIA NO TÉCNICA (COMPONENTE 2) ---
st.divider()
st.header("4. Hallazgos y Recomendaciones para la Dirección")
st.caption("Nota: Esta sección resume los resultados globales de toda la plantilla de 1.470 colaboradores, de manera independiente a los filtros aplicados arriba.")

st.markdown("""
### ¿Qué analicé?
Se revisó la información laboral, salarial y de trayectoria de **1.470 colaboradores** de la organización, proveniente de una base de referencia sobre gestión del talento humano de IBM, con el propósito de identificar qué condiciones comparten las personas que deciden abandonar la empresa frente a quienes permanecen en ella. El estudio abarcó aspectos cotidianos de la vida laboral como el área de trabajo, el cargo desempeñado, el ingreso mensual, los años de experiencia total, la antigüedad en la compañía y la realización de horas extra.

### ¿Qué encontré?
De manera general, **16 de cada 100 colaboradores** —237 personas, equivalentes al 16,1 % de la plantilla— dejaron la organización, mientras que el 83,9 % restante continuó activo. Al analizar los distintos perfiles del personal, sobresalen tres patrones principales:
1. **Diferencia en la remuneración:** Quienes renunciaron percibían un ingreso mensual promedio de **$4.787 USD**, cifra notablemente inferior al promedio de **$6.833 USD** de quienes permanecieron en la empresa. Esta brecha salarial se repite en todas las áreas operativas.
2. **Peso de las horas extra:** Más de la mitad de las personas que abandonaron la compañía (**54 %**) trabajaban horas extra, frente a apenas el **23 %** entre quienes continuaron en sus puestos.
3. **Vulnerabilidad en cargos operativos y perfiles jóvenes:** La salida de personal se concentra con mayor fuerza en colaboradores jóvenes dentro de sus primeros diez años de carrera profesional y en roles comerciales de entrada, destacando el cargo de **Representante de Ventas**, donde casi 4 de cada 10 personas (**39,8 %**) se retiraron.
4. **Progresión salarial según trayectoria laboral:** En la organización se observa que los colaboradores con mayor experiencia profesional suelen ubicarse en las bandas salariales más altas, mientras que quienes inician su carrera perciben ingresos considerablemente menores (con promedios que parten alrededor de los $2.626 USD en cargos comerciales de entrada). Esta tendencia refleja la estructura jerárquica de la compañía, aunque la trayectoria por sí sola no garantiza mayores ingresos ni explica cada diferencia salarial individual, pues influyen el tipo de cargo y el nivel de responsabilidad. Para la gestión del talento, este patrón refuerza la necesidad de revisar las escalas salariales y planes de crecimiento de los perfiles con menos de diez años de experiencia, segmento donde se concentra la mayor rotación.

### ¿Qué significa?
Estos hallazgos muestran que la rotación no ocurre al azar ni afecta por igual a toda la empresa, sino que aparece estrechamente ligada a la combinación de ingresos bajos, sobrecarga por tiempo suplementario y etapas tempranas de trayectoria laboral. Aunque estos factores no demuestran por sí solos una única causa detrás de cada renuncia individual, su presencia simultánea funciona como una señal clara de desgaste. Mantener esta dinámica implica asumir costos recurrentes de selección y entrenamiento, perder productividad durante la curva de aprendizaje de los nuevos ingresos y sobrecargar aún más a los equipos que permanecen.

### ¿Qué se recomendaría?
Con base en la evidencia observada, se sugieren tres acciones concretas para fortalecer la retención del talento:
1. **Revisar la competitividad salarial en cargos de entrada:** Auditar las escalas de compensación de los puestos operativos y comerciales con mayor fuga, especialmente en Representantes de Ventas, para asegurar que sean competitivas frente al mercado.
2. **Gestionar y limitar las horas extra:** Establecer alertas tempranas sobre la carga de trabajo y redistribuir tareas en los equipos con alto tiempo suplementario para prevenir el agotamiento del personal.
3. **Implementar planes de retención temprana:** Diseñar rutas claras de crecimiento, acompañamiento y seguimiento durante los primeros años de vinculación de los colaboradores jóvenes, segmento donde se concentra el mayor riesgo de salida.
""")

st.subheader("Evidencia Visual de los Hallazgos Principales")
col_nar1, col_nar2 = st.columns(2)

with col_nar1:
    tabla_ot = pd.crosstab(df["Attrition"], df["OverTime"], normalize="index") * 100
    datos_ot = pd.DataFrame({
        "Situación": ["Permanece en la empresa", "Renuncia a la empresa"],
        "Porcentaje": [tabla_ot.loc["No", "Yes"], tabla_ot.loc["Yes", "Yes"]]
    })
    fig_nar1, ax_nar1 = plt.subplots(figsize=(6, 4.2))
    barras1 = sns.barplot(
        data=datos_ot,
        x="Situación",
        y="Porcentaje",
        hue="Situación",
        palette=["#2E86AB", "#D90429"],
        legend=False,
        ax=ax_nar1
    )
    for c in barras1.containers:
        ax_nar1.bar_label(c, fmt="%.1f%%", padding=3, fontsize=10, weight="bold")
    ax_nar1.set_title("Porcentaje del Grupo que Trabaja Horas Extra", fontsize=11.5, weight="bold")
    ax_nar1.set_xlabel("")
    ax_nar1.set_ylabel("Porcentaje de Colaboradores")
    ax_nar1.set_ylim(0, 68)
    plt.tight_layout()
    st.pyplot(fig_nar1)
    plt.close(fig_nar1)

with col_nar2:
    tasa_rol = (
        df.groupby("JobRole")["Attrition"]
        .apply(lambda s: s.eq("Yes").mean() * 100)
        .sort_values(ascending=False)
        .reset_index(name="Tasa_Renuncia")
    )
    fig_nar2, ax_nar2 = plt.subplots(figsize=(6, 4.2))
    barras2 = sns.barplot(
        data=tasa_rol,
        x="Tasa_Renuncia",
        y="JobRole",
        color="#3B6998",
        ax=ax_nar2
    )
    for c in barras2.containers:
        ax_nar2.bar_label(c, fmt="%.1f%%", padding=3, fontsize=8.5, weight="bold")
    ax_nar2.set_title("Tasa de Renuncia por Cargo en la Organización", fontsize=11.5, weight="bold")
    ax_nar2.set_xlabel("Porcentaje de Renuncia")
    ax_nar2.set_ylabel("")
    ax_nar2.set_xlim(0, 48)
    plt.tight_layout()
    st.pyplot(fig_nar2)
    plt.close(fig_nar2)
