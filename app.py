# %%writefile app.py
import streamlit as st
import pandas as pd
import magazyn

# Ustawienia strony
st.set_page_config(page_title="System Zarządzania Magazynem", page_icon="🏗️")
st.title("🏗️ Magazyn Materiałów Budowlanych")
st.subheader("Etap 1: Praca w pamięci aplikacji (bez bazy danych)")

# Inicjalizacja stanu sesji (wykonywana tylko raz na sesję użytkownika)
if "towary" not in st.session_state:
    st.session_state["towary"] = magazyn.generuj_towary(seed=42)

# Formularz transakcji (Przyjęcie / Wydanie)
st.markdown("### 📥/📤 Panel Operacyjny")
with st.form("formularz_operacji", clear_on_submit=False):
    opcja = st.radio("Typ operacji:", ["Przyjęcie", "Wydanie"], horizontal=True)
    nazwa_towaru = st.text_input("Nazwa towaru:").strip()
    ilosc = st.number_input("Ilość (sztuki):", min_value=1, step=1, value=1)

    przycisk_zatwierdz = st.form_submit_button("Wykonaj operację")

# Obsługa zdarzenia po zatwierdzeniu formularza
if przycisk_zatwierdz:
    if not nazwa_towaru:
        st.error("Błąd: Nazwa towaru nie może być pusta.")
    else:
        try:
            if opcja == "Przyjęcie":
                st.session_state["towary"] = magazyn.przyjecie(
                    st.session_state["towary"], nazwa_towaru, ilosc
                )
                st.success(f"Pomyślnie przyjęto {ilosc} szt. towaru: '{nazwa_towaru}'.")
            elif opcja == "Wydanie":
                st.session_state["towary"] = magazyn.wydanie(
                    st.session_state["towary"], nazwa_towaru, ilosc
                )
                st.success(f"Pomyślnie wydano {ilosc} szt. towaru: '{nazwa_towaru}'.")
        except ValueError as e:
            st.error(str(e))

# Dodatkowa Funkcja: Filtrowanie i Ostrzeganie o niskim stanie
st.markdown("---")
st.markdown("### 🔍 Podgląd i Filtrowanie Stanów")

pokaz_tylko_niskie = st.checkbox("Pokaż tylko towary z niskim stanem (poniżej 5 sztuk)")

# Pobranie aktualnej tabeli ze stanu sesji
widok_df = st.session_state["towary"].copy()

if pokaz_tylko_niskie:
    widok_df = widok_df[widok_df["liczba"] < 5]
    if widok_df.empty:
        st.info("Brak towarów o niskim stanie magazynowym.")

# Wizualizacja tabeli
st.dataframe(widok_df, use_container_width=True, hide_index=True)

# Ostrzeżenie wizualne o krytycznych stanach (jeśli występują)
progi_krytyczne = st.session_state["towary"][st.session_state["towary"]["liczba"] < 5]
if not progi_krytyczne.empty and not pokaz_tylko_niskie:
    st.warning(f"⚠️ Uwaga! Następujące towary wymagają uzupełnienia zapasów (stan < 5): {', '.join(progi_krytyczne['nazwa'].tolist())}")
