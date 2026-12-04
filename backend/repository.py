"""Private Azure persistence. Secrets are environment-only and never returned."""
import json
import os
import time
import uuid
from functools import lru_cache
from azure.storage.blob import BlobServiceClient, ContentSettings
from azure.data.tables import TableServiceClient
from azure.core.exceptions import ResourceExistsError, ResourceNotFoundError
from cache_engine import build_snapshot


@lru_cache(maxsize=1)
def blobs():
    return BlobServiceClient.from_connection_string(os.environ['APP_STORAGE_CONNECTION'])


@lru_cache(maxsize=1)
def tables():
    return TableServiceClient.from_connection_string(os.environ['APP_STORAGE_CONNECTION'])


def table(name):
    return tables().get_table_client(name)


def entity(name, partition, key):
    try:
        return table(name).get_entity(partition, key)
    except ResourceNotFoundError:
        return None


def read_json(name):
    return json.loads(blobs().get_blob_client('cache', name).download_blob().readall())


def write_json(name, value):
    blobs().get_blob_client('cache', name).upload_blob(
        json.dumps(value, allow_nan=False).encode(), overwrite=True,
        content_settings=ContentSettings(content_type='application/json'))


def process_current():
    """Serialize deliveries; a durable SHA marker skips duplicate blob events.

    Event delivery is at least once. Failed attempts may retry calculations;
    successful published content versions are reused, including across restarts.
    """
    lock = blobs().get_blob_client('cache', 'processor.lock')
    try:
        lock.upload_blob(b'', overwrite=False)
    except ResourceExistsError:
        pass
    with lock.acquire_lease(lease_duration=60):
        source = blobs().get_blob_client('datasets', 'All_Diets.csv')
        raw = source.download_blob().readall()
        import hashlib
        version = hashlib.sha256(raw).hexdigest()
        path = f'versions/{version}.json'
        cached = blobs().get_blob_client('cache', path)
        if cached.exists():
            snapshot = read_json(path)
            outcome = 'reused'
        else:
            snapshot = build_snapshot(raw)
            snapshot['processing_id'] = uuid.uuid4().hex
            # A separate cleaned CSV makes the cleaning result inspectable.
            import csv, io
            output = io.StringIO()
            writer = csv.DictWriter(output, fieldnames=['diet','name','cuisine','protein','carbs','fat'])
            writer.writeheader(); writer.writerows(snapshot['rows'])
            blobs().get_blob_client('cache', f'cleaned/{version}.csv').upload_blob(output.getvalue().encode(), overwrite=True)
            write_json(path, snapshot)
            outcome = 'processed'
        write_json('current.json', {'version': version, 'snapshot': path,
                                    'processed_at': snapshot['processed_at'],
                                    'processing_id': snapshot['processing_id']})
        return {'version': version, 'outcome': outcome, 'processing_id': snapshot['processing_id']}


def current_snapshot():
    pointer = read_json('current.json')
    return read_json(pointer['snapshot'])
