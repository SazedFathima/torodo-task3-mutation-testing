import unittest
from datetime import datetime, timedelta

from refund_engine import (
    Booking,
    Cancellation,
    CancellationNotAllowed,
    Seat,
    quote_refund,
)

DEPART = datetime(2026, 12, 20, 21, 30)


def make_booking(fare_paise=85000, age=34, mode="upi", booked_delta=timedelta(hours=200), seats_count=1):
    seats = tuple(Seat(f"L{i + 1}", fare_paise, age) for i in range(seats_count))
    return Booking("T3PNR", seats, DEPART - booked_delta, DEPART, mode)


class PolicyExactTests(unittest.TestCase):
    def test_r3_exact_72h_charge(self):
        q = quote_refund(make_booking(85000), Cancellation(("L1",), DEPART - timedelta(hours=72)))
        self.assertEqual(q.seats[0].charge_paise, 8500)

    def test_r3_exact_24h_charge(self):
        q = quote_refund(make_booking(120000, mode="card"), Cancellation(("L1",), DEPART - timedelta(hours=24)))
        self.assertEqual(q.seats[0].charge_paise, 30000)

    def test_r3_exact_12h_charge(self):
        q = quote_refund(make_booking(64000), Cancellation(("L1",), DEPART - timedelta(hours=12)))
        self.assertEqual(q.seats[0].charge_paise, 32000)

    def test_r3_exact_4h_charge(self):
        q = quote_refund(make_booking(64000), Cancellation(("L1",), DEPART - timedelta(hours=4)))
        self.assertEqual(q.seats[0].charge_paise, 48000)

    def test_r2_below_4h_refused(self):
        with self.assertRaises(CancellationNotAllowed):
            quote_refund(make_booking(64000), Cancellation(("L1",), DEPART - timedelta(hours=3, minutes=59)))

    def test_r5_minimum_charge_50_rupees(self):
        q = quote_refund(make_booking(32000), Cancellation(("L1",), DEPART - timedelta(hours=96)))
        self.assertEqual(q.seats[0].charge_paise, 5000)

    def test_r5_promo_fare_capped_at_fare(self):
        q = quote_refund(make_booking(4000), Cancellation(("L1",), DEPART - timedelta(hours=96)))
        self.assertEqual(q.seats[0].charge_paise, 4000)

    def test_r6_free_window_15_minutes(self):
        b = Booking("T3PNR", (Seat("L1", 110000, 36),), DEPART - timedelta(hours=50, minutes=15), DEPART, "upi")
        q = quote_refund(b, Cancellation(("L1",), DEPART - timedelta(hours=50)))
        self.assertEqual(q.seats[0].charge_paise, 0)
