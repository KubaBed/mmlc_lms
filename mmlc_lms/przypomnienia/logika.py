"""Przypomnienia o szkoleniu na żywo (0.5.0): logika bez importu frappe, testy w testy/test_przypomnienia.py.

Powód (decyzja Kuby 16.12, plik 55): przypomnienia z MailerLite docierały tylko do kupujących, którzy już byli w bazie
MailerLite (LUCID 17.12: 2 z 5). Platforma ma każdy zapis na kurs, więc to ona wysyła oba maile.

Dwa maile do każdego zapisu na kurs z ustawionym startem szkolenia i linkiem do pokoju:
- PIERWSZE: dzień przed, o godzinie startu;
- DRUGIE: godzinę przed startem.
Znacznik na zapisie to start, dla którego mail już poszedł. Zmiana terminu w kursie unieważnia znaczniki,
więc oba maile wyjdą jeszcze raz, na nowy termin.
"""
from datetime import datetime, timedelta

PIERWSZE = "pierwsze"
DRUGIE = "drugie"

DZIEN = timedelta(hours=24)
GODZINA = timedelta(hours=1)
# Zadanie chodzi co 10 minut. Zapis zrobiony tuż po godzinie wysyłki dostaje jeszcze pierwszy mail,
# późniejszy już nie: ma świeży mail „Zapis na kurs” z terminem, a godzinę przed startem dostanie drugi.
SPOZNIONY_ZAPIS = timedelta(minutes=15)


def do_wyslania(
	start: datetime | None,
	teraz: datetime,
	zapisano: datetime,
	wyslane_1: datetime | None,
	wyslane_2: datetime | None,
) -> str | None:
	"""Które przypomnienie wysłać teraz temu zapisowi (najwyżej jedno). Po starcie szkolenia już żadne."""
	if start is None or teraz >= start:
		return None
	if teraz >= start - GODZINA:
		return None if wyslane_2 == start else DRUGIE
	if teraz >= start - DZIEN:
		if wyslane_1 == start or zapisano >= start - DZIEN + SPOZNIONY_ZAPIS:
			return None
		return PIERWSZE
	return None


def godzina(start: datetime) -> str:
	"""9:30, 10:00 (bez zera na początku, jak w tekstach kancelarii)."""
	return f"{start.hour}:{start.minute:02d}"


def kiedy(start: datetime, teraz: datetime) -> str:
	"""„jutro” albo „dziś” względem dnia wysyłki; zadanie wstrzymane dłużej niż dobę nie wyśle już pierwszego maila."""
	dni = (start.date() - teraz.date()).days
	if dni <= 0:
		return "dziś"
	if dni == 1:
		return "jutro"
	return start.date().strftime("%d.%m.%Y")


def temat(co: str, tytul: str, start: datetime, teraz: datetime) -> str:
	# 16.12, audyt copy: „Dziś o 9:30”, nie „Za godzinę”, bo drugi mail dostaje też osoba zapisana 20 minut przed startem
	if co == DRUGIE:
		return f"{kiedy(start, teraz).capitalize()} o {godzina(start)} zaczynamy szkolenie „{tytul}”"
	return f"{kiedy(start, teraz).capitalize()} o {godzina(start)} szkolenie „{tytul}”"
