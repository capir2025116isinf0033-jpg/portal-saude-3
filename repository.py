import json
import os
import threading
from datetime import datetime

from config.settings import LOCAL_DB, firebase_credentials

_lock = threading.RLock()
_client = None


def _firestore():
    global _client
    if _client is not None:
        return _client
    credentials = firebase_credentials()
    if not credentials:
        return None
    try:
        import firebase_admin
        from firebase_admin import credentials as fb_credentials, firestore
        if not firebase_admin._apps:
            firebase_admin.initialize_app(fb_credentials.Certificate(credentials))
        _client = firestore.client()
    except Exception:
        _client = None
    return _client


def using_firestore():
    return _firestore() is not None


def _ensure_local():
    os.makedirs(os.path.dirname(LOCAL_DB), exist_ok=True)
    if not os.path.exists(LOCAL_DB):
        with open(LOCAL_DB, "w", encoding="utf-8") as f:
            json.dump({"usuarios": [], "historico_medidas": [], "metas": []}, f, ensure_ascii=False, indent=2)


def _local_read():
    _ensure_local()
    with _lock:
        with open(LOCAL_DB, encoding="utf-8") as f:
            return json.load(f)


def _local_write(data):
    with _lock:
        tmp = LOCAL_DB + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, LOCAL_DB)


def collection_all(name):
    db = _firestore()
    if db:
        return [{"id": doc.id, **doc.to_dict()} for doc in db.collection(name).stream()]
    return _local_read().get(name, [])


def collection_get(name, doc_id):
    db = _firestore()
    if db:
        doc = db.collection(name).document(str(doc_id)).get()
        return {"id": doc.id, **doc.to_dict()} if doc.exists else None
    return next((item for item in _local_read().get(name, []) if str(item.get("id")) == str(doc_id)), None)


def collection_set(name, doc_id, payload):
    db = _firestore()
    if db:
        db.collection(name).document(str(doc_id)).set(payload)
        return {"id": str(doc_id), **payload}
    data = _local_read()
    items = data.setdefault(name, [])
    item = {"id": str(doc_id), **payload}
    for index, current in enumerate(items):
        if str(current.get("id")) == str(doc_id):
            items[index] = item
            break
    else:
        items.append(item)
    _local_write(data)
    return item


def collection_add(name, payload, doc_id=None):
    if doc_id is None:
        doc_id = f"{name[:3]}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
    return collection_set(name, doc_id, payload)


def collection_delete(name, doc_id):
    db = _firestore()
    if db:
        db.collection(name).document(str(doc_id)).delete()
        return
    data = _local_read()
    data[name] = [item for item in data.get(name, []) if str(item.get("id")) != str(doc_id)]
    _local_write(data)


def next_user_id():
    ids = []
    for user in collection_all("usuarios"):
        try:
            ids.append(int(user.get("id", 0)))
        except (ValueError, TypeError):
            pass
    return str(max(ids, default=0) + 1)
