import unittest
from datetime import datetime, timedelta, timezone

from scripts import build_departures as board


NOW = datetime(2026, 12, 5, 17, tzinfo=timezone.utc)


def departure(number, minutes, status, **fields):
    return dict(flightType="D", isCommercial=True, FLC="LX", FLN=str(number),
                STD=(NOW + timedelta(minutes=minutes)).isoformat(), statusTextEn=status,
                **fields)


class DepartureSelectionTest(unittest.TestCase):
    def test_closed_rows_give_way_to_later_flights(self):
        feed = [departure(100, -5, "Boarding"), departure(101, 0, "Closed"),
                departure(102, 1, " Gate Closed "), departure(103, 2, "Boarding closed"),
                departure(104, 3, None, statusCode=2),
                departure(105, 4, "", statusCode="2")]
        feed.extend(departure(number, number - 100, "Gate open") for number in range(106, 112))
        rows = board.next_departures(feed, NOW)
        self.assertEqual([row[0].split()[-1] for row in rows], ["100", "106", "107", "108", "109"])

    def test_last_boarding_flight_closing_clears_the_board(self):
        last = departure(100, 5, "Boarding")
        self.assertEqual(board.next_departures([last], NOW)[0][-1], "BOARDING")
        last["statusTextEn"] = "Closed"
        self.assertEqual(board.next_departures([last], NOW), [board.EMPTY] * 5)

    def test_missing_schedule_preserves_last_snapshot(self):
        for feed in ([], [{"flightType": "D", "isCommercial": True}]):
            with self.subTest(feed=feed), self.assertRaises(ValueError):
                board.next_departures(feed, NOW)
