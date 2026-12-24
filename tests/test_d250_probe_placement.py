"""D-250: from 13 Dec 2026 the T_fan wire sat at the terminal and the T_cable wire at the fan exit."""
from datetime import date

from app.thermal_probes import day_of, swapped, to_location_dict, to_location_row, wire_location


def test_day_parsing_and_swap_date():
    assert day_of("13122026#1") == date(2026, 12, 13) and day_of("20261213") == date(2026, 12, 13)
    assert swapped("13122026#4") and not swapped("24102026#1") and not swapped(None)


def test_rows_are_swapped_only_after_the_move():
    row = ["0", "230", "3", "300", "0.5", "40.0", "30.0", "25.0"]       # wires: fan, shaft, cable
    assert to_location_row(row, "13122026#1")[5:8] == ["25.0", "30.0", "40.0"]
    assert to_location_row(row, "24102026#1") == row
    d = {"T_fan": "40", "T_shaft": "30", "T_cable": "25"}
    assert to_location_dict(d, "20261213") == {"T_fan": "25", "T_shaft": "30", "T_cable": "40"}
    assert wire_location("T_fan", date(2026, 12, 13)).startswith("terminal")
    assert wire_location("T_fan", date(2026, 10, 24)) == "fan exit"
