from decimal import Decimal
from pathlib import Path

import pandas as pd
import pytest

from analyzer import analizuj_sprzedaz
from exporter import zapisz_odrzucone, zapisz_raport
from loader import wczytaj_dane
from validator import sprawdz_dane

KATALOG_DANYCH = Path(__file__).resolve().parents[1] / "data"


# testowanie istniejących plików csv
@pytest.mark.parametrize(
    "nazwa, poprawne, odrzucone",
    [
        ("sales_valid.csv", 200, 0),
        ("sales_invalid.csv", 160, 40),
    ],
)
def test_pelny_proces(tmp_path, nazwa, poprawne, odrzucone):
    # krok 1
    dane = wczytaj_dane(KATALOG_DANYCH / nazwa)

    # krok 2
    wynik = sprawdz_dane(dane)

    assert len(wynik["poprawne"]) == poprawne
    assert len(wynik["odrzucone"]) == odrzucone

    # krok 3
    raport = analizuj_sprzedaz(wynik["poprawne"])
    assert raport["liczba_transakcji"] == poprawne
    assert raport["przychod"] > 0

    # krok 4
    sciezka = tmp_path / "raport.csv"
    bledy = tmp_path / "odrzucone.csv"
    zapisz_raport(raport, sciezka)
    zapisz_odrzucone(wynik["odrzucone"], bledy)

    # krok 5
    tabela = pd.read_csv(sciezka, dtype={"przychod_zl": str})

    assert len(pd.read_csv(bledy)) == odrzucone
    assert sum(Decimal(x) for x in tabela["przychod_zl"]) == raport["przychod"]
