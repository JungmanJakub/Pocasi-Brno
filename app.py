import streamlit as st
import pandas as pd
from scipy import stats
import plotly.graph_objects as go
import numpy as np

# --- Konfigurace stránky ---
st.set_page_config(layout="wide", page_title="Predikce klimatu Brno")

# --- Načtení a příprava dat ---
# Použijeme cache, aby se data nenačítala při každé interakci
@st.cache_data
def load_data():
    # Načteme data přímo z Excel souboru a listu "Roční_přehled"
    # Řádek 1 (index 0) v Excelu přeskočíme, protože hlavičky jsou na řádku 2 (index 1)
    
    # !! TADY JE TA OPRAVA !!
    df = pd.read_excel("data.xlsx", sheet_name="Roční_přehled", header=1, usecols="A:D")
    
    # Přejmenujeme sloupce pro snazší práci
    df.columns = ['Rok', 'Vitr', 'Teplota', 'Srazky']
    
    # Odebereme řádky, kde chybí data (pokud nějaké jsou)
    df = df.dropna(subset=['Rok', 'Vitr', 'Teplota', 'Srazky'])
    
    # Ujistíme se, že Rok je celé číslo
    df['Rok'] = df['Rok'].astype(int)
    return df

df = load_data()

# --- Výpočty (to samé co v Excelu) ---

# 1. Lineární regrese pro Teplotu (jako =LINREGRESE)
# Potřebujeme odstranit řádky, kde teplota chybí, aby regrese fungovala
df_temp = df.dropna(subset=['Teplota'])
lin_reg = stats.linregress(df_temp['Rok'], df_temp['Teplota'])
slope = lin_reg.slope      # Sklon (tvoje 'a')
intercept = lin_reg.intercept  # Průsečík (tvoje 'b')

# 2. Průměry pro Vítr a Srážky (jako =AVERAGE)
avg_vitr = df['Vitr'].mean()
avg_srazky = df['Srazky'].mean()

# --- Vytvoření predikcí ---
# Vypočítáme poslední rok s daty, abychom se vyhnuli chybě, pokud by data nebyla kompletní
posledni_rok = df['Rok'].max()

roky_predikce = [
    posledni_rok + 10,  # 10 let
    posledni_rok + 100, # 100 let
    posledni_rok + 1000 # 1000 let
]

predikce = {
    'Rok': roky_predikce,
    'Teplota': [slope * rok + intercept for rok in roky_predikce],
    'Vitr': [avg_vitr] * 3,
    'Srazky': [avg_srazky] * 3,
}
df_predikce = pd.DataFrame(predikce)


# --- Zobrazení stránky ve Streamlitu ---

st.title("📊 Klimatická predikce pro lokalitu Brno")
st.write(f"Analýza historických dat z let {df['Rok'].min()} - {df['Rok'].max()} a extrapolace trendů.")

# --- 1. Výsledná tabulka predikcí ---
st.header("Kvantifikované predikce")
st.dataframe(df_predikce.style.format({
    'Rok': '{:d}',
    'Teplota': '{:.2f} °C',
    'Vitr': '{:.2f} m/s',
    'Srazky': '{:.2f} mm'
}))

# --- 2. Graf predikce teploty (to, co chybělo v Excelu) ---
st.header("Graf predikce teploty")

# Vytvoříme roky pro regresní přímku (od prvního roku do posledního roku predikce)
roky_pro_trend = np.arange(df['Rok'].min(), df_predikce['Rok'].max() + 1)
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

fig.update_layout(title='Historie a predikce průměrné roční teploty',
                   xaxis_title='Rok',
                   yaxis_title='Teplota (°C)')

st.plotly_chart(fig, use_container_width=True)


# --- 3. Diskuse (KLÍČOVÁ ČÁST ÚKOLU!) ---
st.header("Diskuse nejistot, předpokladů a omezení")
st.subheader("Předpoklady modelu")
st.markdown("""
* **Linearita trendu (Teplota):** Model předpokládá, že teplota poroste **stejně rychle** (lineárně) po celých dalších 1000 let.
* **Stacionarita (Vítr a Srážky):** Model předpokládá, že průměrné srážky a rychlost větru se **vůbec nezmění** a budou pouze oscilovat kolem historického průměru.
""")

st.subheader("Omezení a nejistoty")
st.warning("**Extrapolace na 100 a 1000 let je statisticky neplatná.**")
st.markdown("""
Tato jednoduchá lineární extrapolace **není skutečnou klimatickou predikcí**. Slouží pouze jako demonstrace, kam by vedlo slepé prodloužení současného trendu.

1.  **Proč je to špatně?** Klimatický systém není lineární. Teplejší atmosféra pojme více vody (což mění srážky), mění se oceánské proudy a existují body zvratu.
2.  **Chybějící faktory:** Náš model neví nic o příčině oteplování (např. CO2), sluneční aktivitě nebo lidských snahách o zmírnění změny klimatu.
3.  **Závěr k horizontům:**
    * **10 let:** Lineární trend je velmi hrubý odhad, ale dává řádovou představu.
    * **100 let:** Zde už vědci používají komplexní fyzikální modely, nikoliv statistiku z jedné stanice.
    * **1000 let:** Výsledek je zcela hypotetické číslo bez reálné prediktivní hodnoty.
""")

# --- 4. Zobrazení surových dat ---
with st.expander("Zobrazit surová historická data"):
    st.dataframe(df)
