"""Wczytywanie danych sprzedażowych z plików CSV."""

import csv
import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


class BladWczytywania(ValueError):
    """Oznacza problem z odczytem lub strukturą pliku CSV."""


WYMAGANE_KOLUMNY = (
    "id_transakcji",
    "data",
    "produkt",
    "kategoria",
    "ilosc",
    "cena_jednostkowa",
)


def lista_plikow(katalog: Path) -> list[Path]:
    """Zwraca dostępne pliki CSV w katalogu, posortowane po nazwie.

    Args:
        katalog: Katalog z plikami wejściowymi.

    Returns:
        Lista ścieżek do zwykłych plików z rozszerzeniem .csv.

    Raises:
        BladWczytywania: Gdy katalog nie istnieje lub nie można go odczytać.
    """
    try:
        if not katalog.is_dir():
            raise BladWczytywania(f"Katalog danych nie istnieje: {katalog}")
        return sorted(
            (
                sciezka
                for sciezka in katalog.iterdir()
                if sciezka.is_file() and sciezka.suffix.lower() == ".csv"
            ),
            key=lambda sciezka: sciezka.name.casefold(),
        )
    except OSError as blad:
        raise BladWczytywania(f"Nie można odczytać katalogu danych: {blad}") from blad


# print(lista_plikow(Path("dane")))


def wczytaj_dane(sciezka: Path) -> pd.DataFrame:
    """Wczytuje plik CSV bez przedwczesnego konwertowania danych.

    Zachowanie tekstowych wartości jest celowe: nieprawidłowe liczby i daty
    mają zostać wykryte przez walidator, a nie zgubione podczas importu.

    Args:
        sciezka: Ścieżka do pliku CSV (UTF-8, separator przecinek).

    Returns:
        Ramka danych z sześcioma wymaganymi kolumnami w ustalonej kolejności.
        Puste komórki są reprezentowane jako puste ciągi znaków.

    Raises:
        BladWczytywania: Gdy plik jest niedostępny, pusty, uszkodzony,
            nie ma wymaganych kolumn lub zawiera ich duplikaty.
    """
    logger.info("Rozpoczęto wczytywanie danych")
    try:
        if not sciezka.is_file():
            raise BladWczytywania(f"Nie znaleziono pliku: {sciezka}")
        # Pandas automatycznie zmienia nazwy powtarzających się kolumn
        # (np. "produkt" na "produkt.1"), dlatego nagłówek sprawdzamy osobno.
        with sciezka.open("r", encoding="utf-8-sig", newline="") as plik:
            naglowek = next(csv.reader(plik), [])
        if len(naglowek) != len(set(naglowek)):
            raise BladWczytywania("Nagłówek zawiera powtarzające się nazwy kolumn.")
        dane = pd.read_csv(
            sciezka,
            dtype=str,
            keep_default_na=False,
            encoding="utf-8-sig",
            sep=",",
            on_bad_lines="error",
            index_col=False,
        )
    except (
        OSError,
        UnicodeError,
        pd.errors.ParserError,
        pd.errors.EmptyDataError,
    ) as blad:
        logger.exception("Nie udało się wczytać pliku CSV: %s", sciezka.name)
        raise BladWczytywania(f"Nie można wczytać pliku CSV: {blad}") from blad
    except ValueError as blad:
        raise BladWczytywania(f"Nieprawidłowy format CSV: {blad}") from blad

    if dane.empty:
        raise BladWczytywania("Plik nie zawiera żadnych rekordów sprzedaży.")
    if dane.columns.duplicated().any():
        raise BladWczytywania("Nagłówek zawiera powtarzające się nazwy kolumn.")
    brakujace = [kolumna for kolumna in WYMAGANE_KOLUMNY if kolumna not in dane.columns]
    dodatkowe = [kolumna for kolumna in dane.columns if kolumna not in WYMAGANE_KOLUMNY]
    if brakujace or dodatkowe:
        logger.error("Niepoprawna struktura kolumn")

        raise BladWczytywania(
            f"Niepoprawne kolumny. Brakujące: {brakujace or 'brak'}; "
            f"nieoczekiwane: {dodatkowe or 'brak'}."
        )

    logger.info("Wczytano %d rekordów", (len(dane)))
    # logger.debug("kolumny w pliku csv: %s", (list(dane.columns)))
    # %d - liczba całkowita, %s - ciąg znaków, %f - liczba zmiennoprzecinkowa
    # %.4f - liczba zmiennoprzecinkowa z 4 miejscami po przecinku
    # %s - przekazanie tekstu, który zostanie sformatowany przez str() lub repr()
    return dane.loc[:, list(WYMAGANE_KOLUMNY)].copy()
