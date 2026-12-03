from unittest import mock

import unittest


class TestUtils(unittest.TestCase):
    @mock.patch("plone.event.utils.pytz")
    @mock.patch("plone.event.utils.os")
    def test_default_timezone(self, os, pytz):
        from plone.event.utils import default_timezone

        os.environ.keys.return_value = ["TZ"]
        os.environ = mock.MagicMock()
        pytz.timezone().zone = "zone"
        self.assertEqual(default_timezone(), "zone")

    def test_utcoffset_normalize(self):
        from plone.event.utils import utcoffset_normalize

        date = mock.Mock()
        date.replace = mock.Mock(side_effect=KeyError)
        self.assertEqual(utcoffset_normalize(date), date)

    @mock.patch("plone.event.utils.guesstz")
    @mock.patch("plone.event.utils.utctz")
    def test_pydt__missing_zone_is_None(self, utctz, guesstz):
        from plone.event.utils import pydt

        dt = mock.Mock()
        dt.toZone.return_value = dt
        dt.parts.return_value = (2011, 11, 24, 11, 39, 00)
        guesstz.return_value = None
        import pytz

        utctz.return_value = pytz.timezone("UTC")
        pydt(dt)
        self.assertTrue(utctz.called)

    @mock.patch("plone.event.utils.guesstz")
    @mock.patch("plone.event.utils.utctz")
    def test_pydt__missing_zone_is_not_None(self, utctz, guesstz):
        from plone.event.utils import pydt

        dt = mock.Mock()
        import pytz

        utctz.return_value = pytz.timezone("UTC")
        missing_zone = utctz()
        dt.toZone.return_value = dt
        dt.parts.return_value = (2011, 11, 24, 11, 39, 00)
        guesstz.return_value = None
        pydt(dt, missing_zone=missing_zone)
        self.assertEqual(utctz.call_count, 1)

    def test_pydt__wrong_type(self):
        from plone.event.utils import pydt

        self.assertEqual(pydt("wrongtype"), None)

    def test_dt2int_dt_is_None(self):
        from plone.event.utils import dt2int

        self.assertFalse(dt2int(None))

    @mock.patch("plone.event.utils.MAX32", 0)
    @mock.patch("plone.event.utils.utc")
    def test_dt2int_less_MAX32(self, utc):
        from plone.event.utils import dt2int

        dt = mock.Mock()
        dd = mock.Mock()
        utc.return_value = dd
        dd.year = 2011
        dd.month = 11
        dd.day = 24
        dd.hour = 14
        dd.minute = 16
        self.assertRaises(OverflowError, lambda: dt2int(dt))

    @mock.patch("plone.event.utils.MAX32", 1077778937)
    @mock.patch("plone.event.utils.utc")
    def test_dt2int_more_MAX32(self, utc):
        from plone.event.utils import dt2int

        dt = mock.Mock()
        dd = mock.Mock()
        utc.return_value = dd
        dd.year = 2011
        dd.month = 11
        dd.day = 24
        dd.hour = 14
        dd.minute = 16
        value = 1077778936
        self.assertEqual(dt2int(dt), value)

    def test_int2dt_round_trips_every_minute_of_a_year(self):
        from datetime import datetime
        from datetime import timedelta
        from plone.event.utils import dt2int
        from plone.event.utils import int2dt
        from plone.event.utils import utctz

        # Covers every month including December and every day including
        # the 31st, see https://github.com/plone/plone.event/issues/11
        dt = datetime(2019, 1, 1, tzinfo=utctz())
        end = datetime(2020, 1, 2, tzinfo=utctz())
        while dt < end:
            self.assertEqual(int2dt(dt2int(dt)), dt)
            dt += timedelta(hours=1, minutes=7)

    def test_int2dt_round_trips_edge_dates(self):
        from datetime import datetime
        from plone.event.utils import dt2int
        from plone.event.utils import int2dt
        from plone.event.utils import utctz

        for args in (
            (2019, 12, 1, 0, 0),
            (2019, 1, 31, 0, 0),
            (2019, 12, 31, 23, 59),
            (2019, 1, 1, 0, 0),
            (2020, 2, 29, 12, 30),
        ):
            dt = datetime(*args, tzinfo=utctz())
            self.assertEqual(int2dt(dt2int(dt)), dt)
