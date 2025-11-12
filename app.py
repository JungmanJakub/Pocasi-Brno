import streamlit as st
import pandas as pd
from scipy import stats
import plotly.graph_objects as go
import numpy as np

# --- Konfigurace stránky ---
st.set_page_config(layout="wide", page_title="Predikce klimatu Brno")

# --- Načtení a příprava dat ---
@st.cache_data
def load_data():
    df = pd.read_excel("data.xlsx", sheet_name="Roční_přehled", header=1, usecols="A:D")
    df.columns = ['Rok', 'Vitr', 'Teplota', 'Srazky']
    df = df.dropna(subset=['Rok', 'Vitr', 'Teplota', 'Srazky'])
    df['Rok'] = df['Rok'].astype(int)
    return df

df = load_data()

# --- Výpočty (to samé co v Excelu) ---

# 1. Lineární regrese pro Teplotu
df_temp = df.dropna(subset=['Teplota'])
lin_reg = stats.linregress(df_temp['Rok'], df_temp['Teplota'])
slope = lin_reg.slope      # Sklon (tvoje 'a')
intercept = lin_reg.intercept  # Průsečík (tvoje 'b')

# 2. Průměry pro Vítr a Srážky
avg_vitr = df['Vitr'].mean()
avg_srazky = df['Srazky'].mean()

# Pomocná proměnná pro poslední rok
posledni_rok = df['Rok'].max()


# --- Zobrazení stránky ve Streamlitu ---

st.title("📊 Interaktivní klimatická predikce pro Brno")
st.write(f"Analýza historických dat z let {df['Rok'].min()} - {df['Rok'].max()} a extrapolace trendů.")

# --- 1. NOVÁ INTERAKTIVNÍ ČÁST ---
st.header("Predikce pro libovolný rok")
st.write("Zadejte libovolný budoucí rok a zjistěte odhadovanou průměrnou teplotu, vítr a srážky na základě historických trendů.")

# Nastavení výchozího a minimálního roku pro vstup
default_rok = int(posledni_rok + 10)
min_rok = int(posledni_rok + 1)

# Vytvoření číselného vstupu, kam uživatel zadá rok
zvoleny_rok = st.number_input(
    "Zadej budoucí rok:",
    min_value=min_rok,      # Nejde zadat rok v minulosti
    value=default_rok,      # Výchozí hodnota je 10 let v budoucnosti
    step=1,                 # Krok po 1 roce
    format="%d"             # Zobrazit jako celé číslo
)

# Výpočet predikcí pro zadaný rok
pred_teplota = (slope * zvoleny_rok) + intercept
pred_vitr = avg_vitr       # Vítr předpokládáme jako průměr
pred_srazky = avg_srazky   # Srážky předpokládáme jako průměr

# Zobrazení výsledků v hezkých "boxech" (st.metric)
col1, col2, col3 = st.columns(3)
col1.metric(
    label=f"Predikovaná teplota ({zvoleny_rok})",
    value=f"{pred_teplota:.2f} °C"
)
col2.metric(
    label=f"Predikovaný vítr ({zvoleny_rok})",
    value=f"{pred_vitr:.2f} m/s",
    help="Predikce na základě historického průměru."
)
col3.metric(
    label=f"Predikované srážky ({zvoleny_rok})",
    value=f"{pred_srazky:.2f} mm",
    help="Predikce na základě historického průměru."
)

st.markdown("---") # Vizuální oddělovač

# --- 2. Graf predikce teploty ---
st.header("Graf predikce teploty")

# Vytvoříme roky pro regresní přímku (od prvního roku až po zadaný rok)
roky_pro_trend = np.arange(df['Rok'].min(), zvoleny_rok + 1)
trend_teploty = slope * roky_pro_trend + intercept

# Vytvoření interaktivního grafu s Plotly
fig = go.Figure()

# 1. Historická data (tečky)
fig.add_trace(go.Scatter(
    x=df['Rok'], 
    y=df['Teplota'], 
    mode='markers', 
    name='Historická data (teplota)'
))

# 2. Regresní přímka (trend)
fig.add_trace(go.Scatter(
    x=roky_pro_trend, 
    y=trend_teploty, 
    mode='lines', 
    name='Lineární trend', 
    line=dict(color='red', dash='dash')
))

# 3. Zvýraznění bodu, který uživatel vybral
fig.add_trace(go.Scatter(
    x=[zvoleny_rok],
    y=[pred_teplota],
    mode='markers',
    marker=dict(color='red', size=12, symbol='star'),
    name='Tvoje predikce'
))

fig.update_layout(title=f'Historie a predikce průměrné roční teploty do roku {zvoleny_rok}',
                   xaxis_title='Rok',
                   yaxis_title='Teplota (°C)')

st.plotly_chart(fig, use_container_width=True)


# --- 3. Diskuse (KLÍČOVÁ ČÁST ÚKOLU!) ---
st.header("Diskuse nejistot, předpokladů a omezení")
st.subheader("Předpoklady modelu")
st.markdown("""
* **Linearita trendu (Teplota):** Model předpokládá, že teplota poroste **stejně rychle** (lineárně) bez ohledu na to, jaký rok zadáte.
* **Stacionarita (Vítr a Srážky):** Model předpokládá, že průměrné srážky a rychlost větru se **vůbec nezmění** a budou pouze oscilovat kolem historického průměru.
""")

st.subheader("Omezení a nejistoty")
st.warning("**Extrapolace (předpověď) do daleké budoucnosti je statisticky neplatná.**")
st.markdown("""
Tato jednoduchá lineární extrapolace **není skutečnou klimatickou predikcí**. Slouží pouze jako demonstrace, kam by vedlo slepé prodloužení současného trendu.

1.  **Proč je to špatně?** Klimatický systém není lineární. Teplejší atmosféra pojme více vody (což mění srážky), mění se oceánské proudy a existují body zvratu.
2.  **Chybějící faktory:** Náš model neví nic o příčině oteplování (např. CO2), sluneční aktivitě nebo lidských snahách o zmírnění změny klimatu.
3.  **Čím delší predikce, tím větší chyba:**
    * **10 let (např. 2034):** Lineární trend je velmi hrubý odhad, ale dává řádovou představu.
    * **100 let (např. 2124):** Zde už je statistická extrapolace velmi problematická.
    * **1000 let (např. 3024):** Výsledek je zcela hypotetické číslo bez reálné prediktivní hodnoty.
""")

# --- 4. Zobrazení surových dat ---
with st.expander("Zobrazit surová historická data"):
    st.dataframe(df)
