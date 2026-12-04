"""Versioned processing and read-only cache queries; no Azure dependency."""
import hashlib
import math
from datetime import datetime, timezone
from analysis import clean_dataset, summarize


def build_snapshot(raw):
    rows, imputed = clean_dataset(raw)
    charts = {}
    for diet in ['all', *sorted({r['diet'] for r in rows})]:
        result = summarize(rows, imputed, diet)
        charts[diet] = {'charts': result['charts'], 'summary': result['summary']}
    return {'version': hashlib.sha256(raw).hexdigest(),
            'processed_at': datetime.now(timezone.utc).isoformat(),
            'source_bytes': len(raw), 'rows': rows, 'imputed': imputed,
            'views': charts, 'cleaning_runs': 1, 'calculation_runs': 1}


def query_snapshot(snapshot, diet='all', search='', page=1, page_size=10):
    if diet not in snapshot['views']:
        raise ValueError('Choose a valid diet')
    if page < 1 or not 1 <= page_size <= 50 or len(search) > 100:
        raise ValueError('Invalid page, page size or search length')
    rows = [r for r in snapshot['rows'] if (diet == 'all' or r['diet'] == diet)
            and search.casefold() in (r['name']+' '+r['cuisine']).casefold()]
    pages = max(1, math.ceil(len(rows)/page_size))
    page = min(page, pages)
    view = snapshot['views'][diet]
    return {'available_diets': sorted(k for k in snapshot['views'] if k != 'all'),
            'filters': {'diet': diet, 'search': search},
            'summary': {**view['summary'], 'matching_recipes': len(rows)},
            'charts': view['charts'], 'recipes': rows[(page-1)*page_size:page*page_size],
            'pagination': {'page': page, 'pages': pages, 'page_size': page_size, 'total': len(rows)},
            'metadata': {'source': 'Azure Blob Storage persisted cache',
                         'blob': 'All_Diets.csv', 'dataset_version': snapshot['version'],
                         'generated_at': snapshot['processed_at'], 'cache_hit': True,
                         'cleaning_runs': snapshot['cleaning_runs'],
                         'calculation_runs': snapshot['calculation_runs'],
                         'chart_scope': 'Selected diet; keyword search filters recipe table only',
                         'download_bytes': 0}}
