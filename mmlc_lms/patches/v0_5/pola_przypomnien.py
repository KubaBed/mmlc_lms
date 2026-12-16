"""0.5.0: pola przypomnień o szkoleniu na żywo (mmlc_lms/przypomnienia/)."""

from frappe.custom.doctype.custom_field.custom_field import create_custom_fields


def execute():
	create_custom_fields(
		{
			"LMS Course": [
				{
					"fieldname": "mmlc_start",
					"label": "Start szkolenia na żywo",
					"fieldtype": "Datetime",
					"insert_after": "mmlc_dostep_do",
					"description": (
						"Data i godzina startu (czas Warszawy). Razem z linkiem do pokoju włącza przypomnienia: "
						"dzień przed o tej godzinie i godzinę przed startem. Wypełnia panel treści na mmlc.pl."
					),
				},
				{
					"fieldname": "mmlc_pokoj",
					"label": "Link do pokoju ClickMeeting",
					"fieldtype": "Data",
					"options": "URL",
					"insert_after": "mmlc_start",
					"description": "Adres pokoju dla uczestników, trafia do przycisku „Dołącz do szkolenia” w przypomnieniach.",
				},
			],
			"LMS Enrollment": [
				{
					"fieldname": "mmlc_przypomnienie_1",
					"label": "Przypomnienie dzień przed wysłane (dla startu)",
					"fieldtype": "Datetime",
					"insert_after": "mmlc_dostep_do",
					"read_only": 1,
					"description": "Start szkolenia, dla którego poszło przypomnienie. Inny termin w kursie = przypomnienie wyjdzie ponownie.",
				},
				{
					"fieldname": "mmlc_przypomnienie_2",
					"label": "Przypomnienie godzinę przed wysłane (dla startu)",
					"fieldtype": "Datetime",
					"insert_after": "mmlc_przypomnienie_1",
					"read_only": 1,
				},
			],
		},
		update=True,
	)
