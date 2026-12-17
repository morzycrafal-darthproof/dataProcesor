import logging


logger = logging.getLogger(__name__)

# słownik przechowujący statystyki operacji
STATYSTYKI = {}

def rejestruj_operacje(nazwa, sukces=True):
    """Aktualizuje licznik operacji"""
    
    # jeżeli nazwa występuje pierwszy raz, to tworzymy dla niej zestaw liczników
    if nazwa not in STATYSTYKI:
        STATYSTYKI[nazwa] = {
            "wywolania" : 0,
            "sukcesy" : 0,
            "bledy" : 0
        }

    STATYSTYKI[nazwa]["wywolania"] += 1

    if sukces:
        STATYSTYKI[nazwa]["sukcesy"] += 1
    else:
        STATYSTYKI[nazwa]["bledy"] += 1

def pokaz_statystyki():
    """Wyświetla statystyki działania operacji"""

    for nazwa, dane in STATYSTYKI.items():
        # procent nieudanych operacji
        procent = dane["bledy"] / dane["wywolania"] * 100 

        logger.info(
            "%s | Operacje: %d | Sukcesy: %d | Błędy: %d | Błędy: %.2f%%",
            nazwa,
            dane["wywolania"],
            dane["sukcesy"],
            dane["bledy"],
            procent
        )

def resetuj_statystyki():
    """Resetuje statystyki operacji"""
    
    STATYSTYKI.clear()