#!/usr/bin/env python3
"""Build a small, offline discovery preview. Raw history remains in monitor.json.

Dates are mentions, not event dates. This script never changes verified events,
booking availability, source timestamps or the raw monitor evidence.
"""
import argparse
import copy
from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
import re

MAX_NOTICES = 12
MONTHS = {name: i for i, name in enumerate(
    ('jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'), 1)}
DAY = re.compile(
    r'(?<!\d)(?P<iso>20\d{2}[-/.]\d{1,2}[-/.]\d{1,2})(?!\d)|'
    r'(?P<zh>20\d{2}\s*年\s*\d{1,2}\s*月\s*\d{1,2}\s*日)|'
    r'\b(?P<en>\d{1,2}(?:st|nd|rd|th)?\s+(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s*,?\s*20\d{2})\b|'
    r'\b(?P<us>(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}(?:st|nd|rd|th)?\s*,?\s*20\d{2})\b', re.I)
EVENT_WORD = re.compile(r'open[\s_-]*days?|information[\s_-]*days?|info[\s_-]*days?|briefing|taster|seminar|campus\s*tour|開放日|开放日|資訊日|信息日|簡介會|简介会|講座|导赏|導賞', re.I)
SOURCE_FIELDS = ('url', 'kind', 'status', 'checked_at', 'last_success_at', 'http_status',
                 'error', 'changed', 'deferral_reason', 'role', 'official_evidence_url')
NOTICE_FIELDS = ('url', 'source_url', 'title', 'snippet', 'date_mentions', 'first_seen_at', 'last_seen_at')


def exact_days(text):
    """Find valid full calendar days only; academic years never become dates."""
    days = []
    for match in DAY.finditer(text or ''):
        value = match.group()
        try:
            if match.lastgroup in ('iso', 'zh'):
                year, month, day = map(int, re.findall(r'\d+', value))
            else:
                value = re.sub(r'(\d)(?:st|nd|rd|th)', r'\1', value, flags=re.I)
                parts = re.findall(r'[a-z]+|\d+', value.lower())
                if match.lastgroup == 'en':
                    day, month, year = int(parts[0]), MONTHS[parts[1][:3]], int(parts[2])
                else:
                    month, day, year = MONTHS[parts[0][:3]], int(parts[1]), int(parts[2])
            found = date(year, month, day)
            if found not in days:
                days.append(found)
        except (ValueError, KeyError):
            continue
    return days


def source_counts(sources):
    not_checked = sum(s.get('status') in ('not_checked_budget', 'not_checked', 'deferred') for s in sources)
    ok = sum(s.get('status') == 'ok' for s in sources)
    return {'total': len(sources), 'checked': len(sources) - not_checked, 'ok': ok,
            'failed': len(sources) - not_checked - ok, 'not_checked': not_checked}


def build_ui_feed(payload, *, today=None):
    today = today or datetime.now(timezone(timedelta(hours=8))).date()
    feed = {key: copy.deepcopy(payload[key]) for key in
            ('schema_version', 'checked_at', 'completed_at', 'run_status', 'scope', 'scan_mode', 'summary') if key in payload}
    feed.update(notices_scope='bounded_recent_notices',
                policy={'verification': 'Discovery preview only. Date mentions require review; they are not confirmed event or booking dates.',
                        'max_notices_per_school': MAX_NOTICES, 'raw_history': 'monitor.json',
                        'date_mentions_as_of': today.isoformat()}, schools=[])
    totals = {'sources_total': 0, 'sources_checked': 0, 'sources_ok': 0, 'sources_failed': 0,
              'sources_not_checked': 0, 'notices_total': 0, 'notices_included': 0}
    for school in payload.get('schools', []):
        row = {key: copy.deepcopy(school[key]) for key in
               ('id', 'checked_at', 'status', 'attempted_sources') if key in school}
        sources = school.get('sources', [])
        row['sources'] = [{key: copy.deepcopy(source[key]) for key in SOURCE_FIELDS if key in source} for source in sources]
        row['source_counts'] = source_counts(sources)
        current = {(source['url'], key[0], key[1]) for source in sources
                   for key in source.get('current_notice_keys', []) if len(key) == 2}
        notices = []
        for original in school.get('notices', []):
            notice = {key: copy.deepcopy(original[key]) for key in NOTICE_FIELDS if key in original}
            notice['title'] = (notice.get('title') or '')[:160]
            notice['snippet'] = (notice.get('snippet') or '')[:280]
            text = notice['title'] + ' ' + notice['snippet']
            days = exact_days(text)
            notice.update(status='review_required', currently_listed=(
                original.get('source_url', original.get('url')), original.get('url'), original.get('title')) in current,
                future_date_mentions=[day.isoformat() for day in days if day >= today])
            notices.append((notice, bool(EVENT_WORD.search(text)), bool(days)))
        # Dates only rank excerpts. No field in this feed asserts an event date.
        notices.sort(key=lambda item: item[0].get('last_seen_at', ''), reverse=True)
        notices.sort(key=lambda item: (not (item[0]['currently_listed'] and item[0]['future_date_mentions'] and item[1]),
                                       not (item[0]['future_date_mentions'] and item[1]),
                                       not item[0]['currently_listed'], not item[1], not item[2]))
        row.update(notices=[item[0] for item in notices[:MAX_NOTICES]],
                   notices_total=len(notices), notices_scope='bounded_recent_notices')
        feed['schools'].append(row)
        for key, value in row['source_counts'].items():
            totals['sources_' + key] += value
        totals['notices_total'] += len(notices)
        totals['notices_included'] += len(row['notices'])
    feed['ui_summary'] = totals
    return feed


def main(argv=None):
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=root / 'docs/data/monitor.json')
    parser.add_argument('--output', type=Path, default=root / 'docs/data/monitor-ui.json')
    parser.add_argument('--today', type=date.fromisoformat, help='Date boundary for unverified mention ranking')
    args = parser.parse_args(argv)
    feed = build_ui_feed(json.loads(args.input.read_text(encoding='utf-8-sig')), today=args.today)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_suffix('.json.tmp')
    temporary.write_text(json.dumps(feed, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    temporary.replace(args.output)
    print(json.dumps({'output_bytes': args.output.stat().st_size, 'schools': len(feed['schools']), **feed['ui_summary']}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
