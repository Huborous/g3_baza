%%writefile app.py
import streamlit as st
import pandas as pd
import magazyn

# Ustawienia strony
st.set_page_config(page_title="System Zarządzania Magazynem", page_icon="🏗️", layout="wide")
st.title("🏗️ System Zarządzania Magazynem")

# Inicjalizacja stanu sesji
if "towary" not in st.session_state:
    st.session_state["towary"] = magazyn.generuj_towary()

df = st.session_state["towary"]

# Wskaźniki podsumowujące u góry strony
col_stat1, col_stat2 = st.columns(2)
with col_stat1:
    st.metric(label="Suma wszystkich materiałów (szt.)", value=int(df["liczba"].sum()))
with col_stat2:
    niski_stan_count = len(df[df["liczba"] < 5])
    st.metric(label="Towary z niskim stanem (< 5 szt.)", value=niski_stan_count)

# Podział na kolumny dla interfejsu
col_tabela, col_akcje = st.columns([1.2, 1])

with col_tabela:
    st.subheader("Aktualny stan magazynowy")
    st.dataframe(df, use_container_width=True, hide_index=True)

with col_akcje:
    st.subheader("Zarządzaj magazynem")

    zakladka_ruch, zakladka_zamowienie = st.tabs([
