import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

# KATALOG_PROJEKTU = Path(__file__).resolve().parent
KATALOG_PROJEKTU = Path.cwd()
KATALOG_LOGOW = KATALOG_PROJEKTU / "logs"


def konfiguruj_logger():
    """Konfiguracja głównego loggera aplikacji"""

    KATALOG_LOGOW.mkdir(parents=True, exist_ok=True)

    konsola = logging.StreamHandler()
    konsola.setLevel(logging.INFO)

    plik = RotatingFileHandler(
        KATALOG_LOGOW / "app.log",
        # rozmiar uruchamiający rotację (w bajtach)
        maxBytes=1024 * 1024,  # 1 MB
        # maksymalna liczba plików archiwalnych
        backupCount=3,
        encoding="utf-8",
    )
    plik.setLevel(logging.DEBUG)

    logging.basicConfig(
        # Minimalny poziom rejestrowania komunikatów
        level=logging.DEBUG,
        # Format komunikatu
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        # handler określa gdzie ma zostac przekazany komunikat (konsola, plik, itp.)
        handlers=[konsola, plik],
    )


# print(konfiguruj_logger.__doc__)
