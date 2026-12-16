"""Przypomnienia o szkoleniu na żywo (0.5.0): zadanie co 10 minut, logika w przypomnienia/logika.py.

Kurs dostaje przypomnienia, gdy ma oba pola: `mmlc_start` (start szkolenia, czas Warszawy) i `mmlc_pokoj`
(link do pokoju ClickMeeting). Wypełnia je panel treści na mmlc.pl. Mail idzie do każdego zapisu na kurs
(zakup w Easycart i zapis ręczny), z konta „Kursy MMLC” (kursy@mmlc.pl).
Znacznik i mail zapisują się w jednej transakcji: frappe.sendmail tylko dopisuje wiadomość do kolejki,
więc błąd przed commitem cofa jedno i drugie.
"""

import pathlib

import frappe
from frappe.utils import get_datetime, get_url, now_datetime
from frappe.utils.jinja import get_jenv

from mmlc_lms.przypomnienia.logika import (
	DRUGIE,
	DZIEN,
	PIERWSZE,
	do_wyslania,
	godzina,
	kiedy,
	temat,
)

START = "mmlc_start"
POKOJ = "mmlc_pokoj"
ZNACZNIK = {PIERWSZE: "mmlc_przypomnienie_1", DRUGIE: "mmlc_przypomnienie_2"}
SZABLON = pathlib.Path(__file__).with_name("szablon.html")
POMIJAJ = {"Administrator", "Guest"}


def _dt(v):
	return get_datetime(v) if v else None


def wyslij():
	teraz = now_datetime()
	kursy = frappe.get_all(
		"LMS Course",
		filters={START: ["between", [teraz, teraz + DZIEN]], POKOJ: ["is", "set"]},
		fields=["name", "title", "mmlc_termin", START, POKOJ],
	)
	if not kursy:
		return
	szablon = get_jenv().from_string(SZABLON.read_text())
	base = get_url()
	for k in kursy:
		start = get_datetime(k.get(START))
		zapisy = frappe.get_all(
			"LMS Enrollment",
			filters={"course": k.name},
			fields=["name", "member", "creation", *ZNACZNIK.values()],
		)
		for z in zapisy:
			if z.member in POMIJAJ:
				continue
			co = do_wyslania(start, teraz, get_datetime(z.creation), _dt(z.get(ZNACZNIK[PIERWSZE])), _dt(z.get(ZNACZNIK[DRUGIE])))
			if not co:
				continue
			try:
				if not frappe.db.get_value("User", z.member, "enabled"):
					continue
				tresc = szablon.render(
					rodzaj=co,
					tytul=k.title,
					termin=k.get("mmlc_termin"),
					kiedy=kiedy(start, teraz),
					godzina=godzina(start),
					pokoj=k.get(POKOJ),
					kurs_url=f"{base}/lms/courses/{k.name}",
					member=z.member,
					base=base,
				)
				frappe.sendmail(
					recipients=[z.member],
					subject=temat(co, k.title, start, teraz),
					message=tresc,
					reference_doctype="LMS Enrollment",
					reference_name=z.name,
				)
				frappe.db.set_value("LMS Enrollment", z.name, ZNACZNIK[co], start, update_modified=False)
				frappe.db.commit()
			except Exception:  # noqa: BLE001 - jeden błąd nie może zatrzymać przypomnień dla pozostałych
				frappe.db.rollback()
				frappe.log_error(title="Przypomnienie o szkoleniu", message=f"{z.member}, {k.name}\n{frappe.get_traceback()}")
