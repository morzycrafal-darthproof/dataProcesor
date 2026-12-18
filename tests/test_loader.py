import pandas as pd
import pytest

from loader import BladWczytywania, lista_plikow, wczytaj_dane

NAGLOWEK = (
    "id_transakcji,data,produkt,kategoria,ilosc,cena_jednostkowa\n"
)
REKORD = "1,2026-01-01,Mysz,Elektronika,2,49.99\n"



# testy funkcji lista_plikow() są w tym pliku, ponieważ funkcja ta jest wywoływana przez walidator.
def test_lista_plikow(tmp_path):
    # ARRANGE
    (tmp_path / "sprzedaz.csv").touch()

    # ACT
    wynik = lista_plikow(tmp_path)
    # ASSERT
    assert len(wynik) == 1
    assert wynik[0] == tmp_path / "sprzedaz.csv"


def test_lista_plikow_pusty_katalog(tmp_path):
    # Przypadek brzegowy - katalog nie zawiera plików
    wynik = lista_plikow(tmp_path)
    assert wynik == []

def test_lista_plikow_sortowanie(tmp_path):
    # ARRANGE
    (tmp_path / "z.csv").touch()
    (tmp_path / "a.csv").touch()
    (tmp_path / "b.csv").touch()

    # ACT
    wynik = lista_plikow(tmp_path)

    # ASSERT
    assert [plik.name for plik in wynik] == ["a.csv", "b.csv", "z.csv"]


def test_lista_plikow_filtrowanie(tmp_path):
    # ARRANGE
    (tmp_path / "dane.csv").touch()
    (tmp_path / "dane.txt").touch()
    (tmp_path / "dane.docx").touch()

    # ACT
    wynik = lista_plikow(tmp_path)

    # ASSERT
    assert wynik == [tmp_path / "dane.csv"]


def test_lista_plikow_nieistniejacy_katalog(tmp_path):
    with pytest.raises(
        BladWczytywania,
        match="Katalog danych nie istnieje"
    ):
        lista_plikow(tmp_path / "brak")
# Błąd odczytu pliku (PermissionError) nie jest testowany, ponieważ pytest nie pozwala na zmianę uprawnień katalogu w systemie Windows.
# Duże litery w rozszerzeniu pliku

# testy funkcji wczytaj_dane() są w pliku test_validator.py, ponieważ funkcja ta jest wywoływana przez walidator.
def test_wczytaj_dane_poprawny_plik(tmp_path):
    plik = tmp_path / "dane.csv"
    plik.write_text(NAGLOWEK +  REKORD, encoding="utf-8")

    wynik = wczytaj_dane(plik)


    # sprawdzanie ty zwróconego obiektu, a nie zawartości ramki danych, ponieważ zawartość jest testowana w testach walidatora
    assert isinstance(wynik, pd.DataFrame)

    # sprawdzanie liczby wierszy i kolumn, aby upewnić się, że plik został wczytany poprawnie
    assert wynik.shape == (1, 6)

    # sprawdzanie wartości w pierwszym wierszu, aby upewnić się, że dane zostały wczytane poprawnie
    assert wynik.iloc[0]["produkt"] == "Mysz"
