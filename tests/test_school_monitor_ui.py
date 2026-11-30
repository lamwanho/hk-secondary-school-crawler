"""Offline contracts for a bounded discovery feed; never verified event data."""
import copy
from datetime import date
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class MonitorUITests(unittest.TestCase):
    def setUp(self):
        script = ROOT / 'scripts/school-monitor-ui.py'
        self.assertTrue(script.exists(), 'compact monitor feed generator is missing')
        spec = importlib.util.spec_from_file_location('monitor_ui', script)
        self.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.m)

    def notice(self, title, *, url='https://school.edu.hk/admission', seen='2026-11-29T00:00:00Z'):
        return {'url': url, 'source_url': 'https://school.edu.hk/', 'title': title,
                'snippet': title, 'date_mentions': [], 'status': 'review_required',
                'first_seen_at': '2026-10-01T00:00:00Z', 'last_seen_at': seen}

    def payload(self, notices):
        return {'checked_at': '2026-11-29T00:00:00Z', 'summary': {'schools_total': 478, 'sources_checked': 2},
                'schools': [{'id': str(i), 'status': 'partial', 'checked_at': '2026-11-29T00:00:00Z',
                             'sources': [], 'notices': notices if i == 0 else []} for i in range(478)]}

    def test_keeps_all_schools_summary_and_source_evidence_without_bulk(self):
        payload = self.payload([self.notice('Open Day 5 December 2026')])
        sources = [{'url': f'https://school.edu.hk/{i}', 'status': 'not_checked_budget' if i else 'http_error',
                    'checked_at': '2026-11-28', 'last_success_at': '2026-11-20',
                    'changed': None, 'error': 'HTTP 403' if i == 0 else None,
                    'content_hash': 'bulk', 'etag': 'bulk', 'current_notice_keys': []} for i in range(40)]
        payload['schools'][0]['sources'] = sources
        before = copy.deepcopy(payload)
        feed = self.m.build_ui_feed(payload, today=date(2026, 11, 30))
        self.assertEqual(payload, before)
        self.assertEqual(len(feed['schools']), 478)
        self.assertEqual(feed['summary'], payload['summary'])
        self.assertEqual(feed['checked_at'], payload['checked_at'])
        row = feed['schools'][0]
        self.assertEqual(len(row['sources']), 40)
        self.assertEqual(row['sources'][0]['error'], 'HTTP 403')
        self.assertEqual(row['sources'][0]['last_success_at'], '2026-11-20')
        self.assertNotIn('content_hash', row['sources'][0])
        self.assertNotIn('current_notice_keys', row['sources'][0])
        self.assertEqual(row['source_counts'], {'total': 40, 'checked': 1, 'ok': 0, 'failed': 1, 'not_checked': 39})
        self.assertEqual(feed['ui_summary']['sources_not_checked'], 39)

    def test_bounds_notices_and_prefers_current_exact_future_day_over_year_only(self):
        notices = [self.notice(f'Admissions 2027/28 {i}') for i in range(20)]
        future = self.notice('Open Day: 5th December 2026')
        notices += [future, self.notice('Past Open Day 1 December 2025')]
        payload = self.payload(notices)
        payload['schools'][0]['sources'] = [{'url': 'https://school.edu.hk/', 'status': 'ok',
            'current_notice_keys': [[future['url'], future['title']]]}]
        row = self.m.build_ui_feed(payload, today=date(2026, 11, 30))['schools'][0]
        self.assertEqual(len(row['notices']), 12)
        self.assertEqual(row['notices_total'], 22)
        self.assertEqual(row['notices_scope'], 'bounded_recent_notices')
        self.assertEqual(row['notices'][0]['title'], future['title'])
        self.assertTrue(row['notices'][0]['currently_listed'])
        self.assertFalse(row['notices'][1]['currently_listed'])
        self.assertNotIn('start_date', row['notices'][0])
        self.assertEqual(row['notices'][0]['status'], 'review_required')
        self.assertEqual(row['notices'][0]['first_seen_at'], future['first_seen_at'])
        self.assertEqual(row['notices'][0]['future_date_mentions'], ['2026-12-05'])

    def test_exact_dates_reject_academic_years_invalid_dates_and_keep_ordinals(self):
        days = self.m.exact_days('2027/28 2027-2028 2026-02-31 5th December 2026; 12 December, 2026; 2026 年 12 月 19 日')
        self.assertEqual(days, [date(2026, 12, 5), date(2026, 12, 12), date(2026, 12, 19)])
        self.assertEqual(self.m.exact_days('2027/28 and 2027'), [])
        self.assertEqual(self.m.exact_days('12026-12-05 and 2026-12-123'), [])

    def test_stale_future_notice_stays_review_required_and_not_current(self):
        old = self.notice('Open day 2026年12月5日', seen='2026-10-01T00:00:00Z')
        row = self.m.build_ui_feed(self.payload([old]), today=date(2026, 11, 30))['schools'][0]
        notice = row['notices'][0]
        self.assertFalse(notice['currently_listed'])
        self.assertEqual(notice['last_seen_at'], old['last_seen_at'])
        self.assertEqual(notice['status'], 'review_required')
        self.assertNotIn('start_date', notice)

    def test_exact_dates_are_only_mentions_including_deadlines_and_cms_ranges(self):
        notice = self.notice('Info Day Date: 5th December 2026. Registration closes 1 December 2026. 07 Nov - 14 Dec 2026')
        row = self.m.build_ui_feed(self.payload([notice]), today=date(2026, 11, 30))['schools'][0]
        self.assertEqual(row['notices'][0]['future_date_mentions'], ['2026-12-05', '2026-12-01', '2026-12-14'])
        self.assertNotIn('event_date', row['notices'][0])
        self.assertEqual(row['notices'][0]['status'], 'review_required')


if __name__ == '__main__':
    unittest.main()
