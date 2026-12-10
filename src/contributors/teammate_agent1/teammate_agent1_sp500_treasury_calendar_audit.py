"""Audit the published snapshots offline; never modify or impute observations."""
import hashlib
import json
from collections import Counter
from pathlib import Path

import pandas as pd
from pandas.tseries.holiday import GoodFriday, USFederalHolidayCalendar


def main():
    root = Path(__file__).resolve().parents[3]
    base = root / 'shared_data' / '2026-10-25'
    frames = {}
    for name in ('sp500_price', 'us_10y_yield'):
        folder = base / name
        manifest = json.loads((folder / 'manifest.json').read_text())
        for filename, key in [('data.csv', 'csv_sha256'), ('source.raw', 'raw_sha256')]:
            assert hashlib.sha256((folder / filename).read_bytes()).hexdigest() == manifest[key]
        frames[name] = pd.read_csv(folder / 'data.csv')
        assert not frames[name]['date'].duplicated().any()
    sp, treasury = frames['sp500_price'], frames['us_10y_yield']
    raw = json.loads((base / 'us_10y_yield' / 'source.raw').read_text())
    observations = [row for page in raw['pages'] for row in page['observations']]
    missing = set(treasury.loc[treasury.value.isna(), 'date'])
    assert missing == {row['date'] for row in observations if row['value'] == '.'}
    holidays = USFederalHolidayCalendar().holidays('2010-01-01', '2026-12-31', return_name=True)
    names = {day.strftime('%Y-%m-%d'): name for day, name in holidays.items()}
    good_fridays = set(GoodFriday.dates('2010-01-01', '2026-12-31').strftime('%Y-%m-%d'))
    a = set(sp.loc[sp.value.notna(), 'date'])
    b = set(treasury.loc[treasury.value.notna(), 'date'])
    result = {
        'snapshot': '2026-10-25',
        'pandas_version': pd.__version__,
        'sp500_numeric': len(a), 'treasury_rows': len(treasury), 'treasury_numeric': len(b),
        'source_missing_markers_match_csv': True,
        'treasury_missing': len(missing),
        'missing_federal_holiday_matches': len(missing & names.keys()),
        'missing_good_friday_matches': len(missing & good_fridays),
        'missing_other_dates': sorted(missing - names.keys() - good_fridays),
        'common_numeric_dates': len(a & b),
        'sp500_only_count': len(a - b), 'treasury_only_count': len(b - a),
        'net_extra_sp500': len(a) - len(b),
        'sp500_only_categories': dict(sorted(Counter(names.get(d, 'Other') for d in a - b).items())),
        'sp500_only_dates': sorted(a - b), 'treasury_only_dates': sorted(b - a),
        'limitation': 'Calendar matches are descriptive, not verified source publication schedules or historical availability.'
    }
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
