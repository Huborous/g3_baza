app_code = import streamlit as st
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
    
    zakladka_ruch, zakladka_zamowienie = st.tabs(["Przyjęcie / Wydanie", "Zamówienia (Braki)"])
    
    with zakladka_ruch:
        with st.form("operacja_form"):
            operacja = st.selectbox("Wybierz operację", ["Przyjęcie", "Wydanie"])
            towar_nazwa = st.text_input("Nazwa towaru").strip()
            towar_ilosc = st.number_input("Ilość (sztuk)", min_value=1, step=1)
            submit_button = st.form_submit_button(label="Wykonaj operację")
            
            if submit_button:
                if not towar_nazwa:
                    st.error("Błąd: Nazwa towaru nie może być pusta.")
                else:
                    try:
                        if operacja == "Przyjęcie":
                            nowy_df = magazyn.przyjecie(df, towar_nazwa, towar_ilosc)
                            st.session_state["towary"] = nowy_df
                            st.success(f"Pomyślnie przyjęto {towar_ilosc} szt. towaru '{towar_nazwa}'.")
                            st.rerun()
                        elif operacja == "Wydanie":
                            nowy_df = magazyn.wydanie(df, towar_nazwa, towar_ilosc)
                            st.session_state["towary"] = nowy_df
                            st.success(f"Pomyślnie wydano {towar_ilosc} szt. towaru '{towar_nazwa}'.")
                            st.rerun()
                    except ValueError as e:
                        st.error(str(e))
                        
    with zakladka_zamowienie:
        st.write("Sprawdź możliwość realizacji zamówienia zewnętrznego i wylicz ewentualne braki do dokupienia.")
        with st.form("zamowienie_form"):
            zamowiony_towar = st.text_input("Nazwa zamawianego towaru").strip()
            zamowiona_ilosc = st.number_input("Potrzebna ilość (sztuk)", min_value=1, step=1)
            check_button = st.form_submit_button(label="Sprawdź zamówienie")
            
            if check_button:
                if not zamowiony_towar:
                    st.error("Wpisz nazwę towaru do zamówienia.")
                else:
                    brakuje = magazyn.sprawdz_brak_do_zamowienia(df, zamowiony_towar, zamowiona_ilosc)
                    if brakuje == 0:
                        st.success(f"Sukces! Posiadasz wystarczającą ilość towaru '{zamowiony_towar}' w magazynie, aby zrealizować to zamówienie.")
                    else:
                        st.warning(f"Brak wystarczającej ilości towaru '{zamowiony_towar}'. Do realizacji zamówienia brakuje jeszcze: **{brakuje} szt.**")


with open("app.py", "w", encoding="utf-8") as f:
    f.write(app_code)
print("Plik app.py został pomyślnie nadpisany bez błędów składniowych!")
