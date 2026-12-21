%%writefile magazyn.py
import random
import pandas as pd

def generuj_towary(seed=42) -> pd.DataFrame:
    """
    Generuje początkowy stan magazynu przy użyciu ziarna losowości (seed),
    zapewniając powtarzalność danych.
    """
    rng = random.Random(seed)

    # Przykładowe nazwy towarów dla wariantu: Materiały budowlane
    nazwy_towarow = [
        "Cegła ceramiczna",
        "Cement portlandzki",
        "Wełna mineralna",
        "Płyta gipsowo-kartonowa",
        "Piasek budowlany",
        "Pianka montażowa",
        "Stal zbrojeniowa",
        "Styropian fasadowy"
    ]

    dane = []
    for nazwa in nazwy_towarow:
        # Losowa liczba sztuk od 3 do 25
        liczba = rng.randint(3, 25)
        dane.append({"nazwa": nazwa, "liczba": liczba})

    return pd.DataFrame(dane)

def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """
    Przyjmuje towar do magazynu. Zwraca nowy DataFrame (kopia).
    """
    nowy_df = df.copy()
    nazwa_znormalizowana = nazwa.strip()

    # Sprawdzenie, czy towar już istnieje (ignorując wielkość liter przy porównaniu)
    maska = nowy_df["nazwa"].str.lower() == nazwa_znormalizowana.lower()

    if maska.any():
        # Zwiększenie liczby istniejącego towaru
        index = nowy_df[maska].index[0]
        nowy_df.loc[index, "liczba"] += n
    else:
        # Dodanie nowego wiersza za pomocą pd.concat
        nowy_wiersz = pd.DataFrame([{"nazwa": nazwa_znormalizowana, "liczba": n}])
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return nowy_df

def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """
    Wydaje towar z magazynu. Zgłasza ValueError w przypadku braku towaru lub zbyt małej ilości.
    """
    nowy_df = df.copy()
    nazwa_znormalizowana = nazwa.strip().lower()

    maska = nowy_df["nazwa"].str.lower() == nazwa_znormalizowana

    if not maska.any():
        raise ValueError(f"Błąd: Towar '{nazwa}' nie istnieje w magazynie.")

    index = nowy_df[maska].index[0]
    obecny_stan = nowy_df.loc[index, "liczba"]

    if obecny_stan < n:
        raise ValueError(f"Błąd: Niewystarczająca ilość towaru '{nazwa}' (Dostępne: {obecny_stan}, żądano: {n}).")

    # Pomniejszenie stanu magazynowego
    nowy_df.loc[index, "liczba"] = obecny_stan - n

    return nowy_df

def sprawdz_brak_do_zamowienia(df: pd.DataFrame, nazwa: str, n: int) -> int:
    """
    Sprawdza, ile sztuk brakuje do realizacji zamówienia na n sztuk.
    Zwraca 0, jeśli stan jest wystarczający, lub liczbę brakujących sztuk.
    """
    nazwa_znormalizowana = nazwa.strip().lower()
    maska = df["nazwa"].str.lower() == nazwa_znormalizowana
    
    if not maska.any():
        return n
    
    obecny_stan = df[maska]["liczba"].values[0]
    if obecny_stan >= n:
        return 0
    else:
        return n - obecny_stan
