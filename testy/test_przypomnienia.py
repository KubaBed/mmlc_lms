"""Przypomnienia o szkoleniu na żywo (0.5.0). Wartości oczekiwane wpisane ręcznie."""
from datetime import datetime

from mmlc_lms.przypomnienia.logika import (
	DRUGIE,
	PIERWSZE,
	do_wyslania,
	godzina,
	kiedy,
	temat,
)

START = datetime(2027, 1, 12, 10, 0)  # DIWASS
DAWNO = datetime(2026, 12, 1, 12, 0)  # zakup na długo przed szkoleniem


def co(teraz, zapisano=DAWNO, w1=None, w2=None, start=START):
	return do_wyslania(start, teraz, zapisano, w1, w2)


# pierwszy mail: dzień przed, o godzinie startu

def test_dwa_dni_przed_nic():
	assert co(datetime(2027, 1, 10, 10, 0)) is None


def test_minute_przed_oknem_nic():
	assert co(datetime(2027, 1, 11, 9, 59)) is None


def test_dzien_przed_o_godzinie_startu_pierwszy():
	assert co(datetime(2027, 1, 11, 10, 0)) == PIERWSZE


def test_pierwszy_wyslany_nie_wychodzi_drugi_raz():
	assert co(datetime(2027, 1, 11, 10, 10), w1=START) is None


def test_zadanie_wstrzymane_nadrabia_pierwszy_mail_tego_samego_dnia():
	# platforma stała w nocy: rano przed startem pierwszy mail i tak wychodzi
	assert co(datetime(2027, 1, 12, 7, 0)) == PIERWSZE


def test_zapis_tuz_po_godzinie_wysylki_dostaje_pierwszy():
	assert co(datetime(2027, 1, 11, 10, 10), zapisano=datetime(2027, 1, 11, 10, 5)) == PIERWSZE


def test_zapis_pozniej_czeka_na_drugi():
	assert co(datetime(2027, 1, 11, 15, 0), zapisano=datetime(2027, 1, 11, 14, 0)) is None


# drugi mail: godzinę przed startem

def test_godzine_przed_drugi():
	assert co(datetime(2027, 1, 12, 9, 0), w1=START) == DRUGIE


def test_drugi_wyslany_nie_wychodzi_drugi_raz():
	assert co(datetime(2027, 1, 12, 9, 10), w1=START, w2=START) is None


def test_w_ostatniej_godzinie_bez_pierwszego_idzie_tylko_drugi():
	assert co(datetime(2027, 1, 12, 9, 30)) == DRUGIE


def test_zakup_pol_godziny_przed_startem_dostaje_drugi():
	assert co(datetime(2027, 1, 12, 9, 40), zapisano=datetime(2027, 1, 12, 9, 35)) == DRUGIE


def test_po_starcie_nic():
	assert co(datetime(2027, 1, 12, 10, 0)) is None
	assert co(datetime(2027, 1, 12, 11, 0)) is None


# zmiana terminu

def test_nowy_termin_unieważnia_znaczniki_starego():
	stary = datetime(2026, 12, 10, 10, 0)
	assert co(datetime(2027, 1, 11, 10, 0), w1=stary, w2=stary) == PIERWSZE
	assert co(datetime(2027, 1, 12, 9, 0), w1=START, w2=stary) == DRUGIE


def test_kurs_bez_startu_nic():
	assert do_wyslania(None, datetime(2027, 1, 12, 9, 0), DAWNO, None, None) is None


# teksty

def test_godzina_bez_zera():
	assert godzina(datetime(2026, 12, 17, 9, 30)) == "9:30"
	assert godzina(START) == "10:00"


def test_kiedy():
	assert kiedy(START, datetime(2027, 1, 11, 10, 0)) == "jutro"
	assert kiedy(START, datetime(2027, 1, 12, 7, 0)) == "dziś"


def test_tematy():
	assert temat(PIERWSZE, "LUCID w praktyce", datetime(2026, 12, 17, 9, 30), datetime(2026, 12, 16, 9, 30)) == "Jutro o 9:30 szkolenie „LUCID w praktyce”"
	assert temat(DRUGIE, "LUCID w praktyce", datetime(2026, 12, 17, 9, 30), datetime(2026, 12, 17, 8, 30)) == "Dziś o 9:30 zaczynamy szkolenie „LUCID w praktyce”"
