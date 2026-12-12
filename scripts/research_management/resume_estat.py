"""Resume e-Stat snapshots with fail-closed pagination and no credential persistence."""
import hashlib
import json
import re
import threading
import time
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

from acquisition_qa import JST, atomic_write, digest, write_json

ENDPOINT = "https://api.e-stat.go.jp/rest/3.0/app/json/getStatsData"
PARAMETER = re.compile(r"statsDataId|lang|(?:cd(?:Area|Time|Tab|Cat(?:0[1-9]|1[0-5]))(?:From|To)?)|(?:lv(?:Area|Time|Tab|Cat(?:0[1-9]|1[0-5])))|(?:annotationGetFlg|metaGetFlg|explanationGetFlg)")
REQUEST_LOCK = threading.Lock()
NEXT_REQUEST = 0.0


class RateLimited(Exception):
    """The service or run has requested a pause."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("ESTAT_REDIRECT_BLOCKED")


def filters(parameters):
    scope = {}
    for key, value in parameters.items():
        if key in {"startPosition", "limit"}:
            continue
        if not PARAMETER.fullmatch(key) or not isinstance(value, (str, int)):
            raise ValueError("Unexpected API filter")
        scope[key] = str(value)
    if not re.fullmatch(r"[0-9]{10}", scope.get("statsDataId", "")):
        raise ValueError("Invalid statsDataId")
    return scope


def decode_page(obj):
    body = obj.get("data", obj)["GET_STATS_DATA"]
    if int(body["RESULT"]["STATUS"]) != 0:
        raise ValueError(f"ESTAT_RESPONSE_STATUS_{body['RESULT']['STATUS']}")
    data = body["STATISTICAL_DATA"]
    info = data["RESULT_INF"]
    table = data.get("TABLE_INF") or {}
    rows = data["DATA_INF"]["VALUE"]
    rows = rows if isinstance(rows, list) else [rows]
    return info, table, rows


def key_for(row):
    # Unit is a checked attribute, so differing units cannot hide a duplicate coordinate.
    return tuple(sorted((k, str(v)) for k, v in row.items() if k.startswith("@") and k != "@unit"))


def validate_row(row, scope):
    if "$" not in row or not key_for(row):
        raise ValueError("Missing value field or coordinates")
    for parameter, value in scope.items():
        match = re.fullmatch(r"cd(Area|Time|Tab|Cat\d+)(From|To)?", parameter)
        if not match:
            continue
        axis, bound = match.groups()
        observed = row.get("@" + axis.lower())
        if observed is None:
            raise ValueError(f"Missing requested dimension {axis}")
        observed = str(observed)
        if not bound and observed not in value.split(","):
            raise ValueError(f"Response outside requested filter {axis}")
        if bound and ((bound == "From" and observed < value) or (bound == "To" and observed > value)):
            raise ValueError(f"Response outside requested range {axis}")


def request_page(scope, cursor, limit, app_id, deadline):
    global NEXT_REQUEST
    params = {**scope, "startPosition": cursor, "limit": limit}
    for attempt in range(4):
        if time.monotonic() + 16 >= deadline:
            raise RateLimited("DEADLINE_CHECKPOINTED")
        try:
            with REQUEST_LOCK:
                time.sleep(max(0, NEXT_REQUEST - time.monotonic()))
                NEXT_REQUEST = time.monotonic() + 1.25
                request = Request(ENDPOINT + "?" + urlencode({**params, "appId": app_id}),
                                  headers={"User-Agent": "ResearchAcquisitionQA/1.0"})
                with build_opener(NoRedirect()).open(request, timeout=12) as response:
                    raw = response.read(8_000_001)
            if len(raw) > 8_000_000:
                raise ValueError("ESTAT_PAGE_SIZE_LIMIT")
            obj = json.loads(raw)
            if app_id.encode() in raw or app_id in json.dumps(obj, ensure_ascii=False):
                raise ValueError("CREDENTIAL_IN_UPSTREAM_RESPONSE")
            status = obj.get("GET_STATS_DATA", {}).get("RESULT", {}).get("STATUS")
            if status in (107, "107"):
                raise RateLimited("ESTAT_QUOTA_REACHED")
            return {"data": obj, "provenance": {"parameters": params,
                    "adapter": "official_e-stat", "retrievedAtJST": datetime.now(JST).isoformat(),
                    "apiResponseSha256": hashlib.sha256(raw).hexdigest()}}
        except HTTPError as exc:
            # Never allow an exception containing a credential-bearing URL into logs.
            if attempt == 3 or exc.code not in {408, 429, 500, 502, 503, 504}:
                raise ValueError(f"ESTAT_HTTP_{exc.code}") from None
            retry = exc.headers.get("Retry-After")
            if retry and (not retry.isdecimal() or int(retry) > 30):
                raise RateLimited("ESTAT_RETRY_AFTER_DEFERRED") from None
            delay = max(2 ** attempt, int(retry or 0))
        except (URLError, TimeoutError, OSError):
            if attempt == 3:
                raise ValueError("ESTAT_NETWORK_FAILURE") from None
            delay = 2 ** attempt
        if time.monotonic() + delay + 16 >= deadline:
            raise RateLimited("DEADLINE_CHECKPOINTED")
        time.sleep(delay)
    raise AssertionError("Retry loop did not terminate")


def resume(directory, scope, seed_pages, app_id, max_pages, deadline):
    page_dir = directory / "pages"
    manifest_path = directory / "checkpoint.json"
    page_dir.mkdir(parents=True, exist_ok=True)
    state = {"filters": scope, "next_position": 1, "total_number": None, "pages": [], "retry_count": 0,
             "table_updated": None, "values": 0, "status": "PARTIAL", "unit_counts": {},
             "missing_or_symbol_values": 0}
    if manifest_path.exists():
        prior = json.loads(manifest_path.read_text())
        if prior["filters"] != scope:
            raise ValueError("Checkpoint uses different filters")
        state["retry_count"] = prior.get("retry_count", 0)
    else:
        prior = {"pages": []}
    seen = set()
    axes = {}

    def append(obj, raw, persist=True):
        p = obj.get("provenance", {}).get("parameters", {})
        if filters(p) != scope:
            raise ValueError("Page filters differ")
        info, table, rows = decode_page(obj)
        lo, hi, total = (int(info[k]) for k in ("FROM_NUMBER", "TO_NUMBER", "TOTAL_NUMBER"))
        cursor = state["next_position"]
        if lo != cursor or int(p.get("startPosition", 1)) != lo or hi - lo + 1 != len(rows) or hi > total:
            raise ValueError("Gap or invalid e-Stat page bounds")
        if str(table.get("@id", scope["statsDataId"])) != scope["statsDataId"]:
            raise ValueError("Unexpected response table")
        version = table.get("UPDATED_DATE")
        if state["pages"] and (state["total_number"] != total or
                (version and state["table_updated"] and version != state["table_updated"])):
            raise ValueError("Official source revision or total changed during pagination")
        new_keys = set()
        units = {}
        new_axes = {}
        missing = 0
        for row in rows:
            validate_row(row, scope)
            key = key_for(row)
            if key in seen or key in new_keys:
                raise ValueError("Duplicated source coordinate")
            new_keys.add(key)
            for axis, value in key:
                new_axes.setdefault(axis, set()).add(value)
            unit = str(row.get("@unit", "not_recorded"))
            units[unit] = units.get(unit, 0) + 1
            missing += not bool(re.fullmatch(r"[-+]?\d+(?:\.\d+)?", str(row["$"]).strip()))
        next_key = int(info.get("NEXT_KEY") or obj.get("provenance", {}).get(
            "pagination", {}).get("NEXT_KEY") or hi + 1)
        if next_key != hi + 1:
            raise ValueError("Non-contiguous NEXT_KEY")
        name = f"{lo:08d}.json"
        saved = page_dir / name
        value_hash = digest(raw)
        if saved.exists():
            if digest(saved.read_bytes()) != value_hash:
                raise ValueError("Page differs from saved bytes")
        else:
            atomic_write(saved, raw)
        seen.update(new_keys)
        for axis, values in new_axes.items():
            axes.setdefault(axis, set()).update(values)
        state["pages"].append({"file": name, "sha256": value_hash, "start": lo, "end": hi,
                               "retrieved_at_jst": obj.get("provenance", {}).get("retrievedAtJST"),
                               "response_sha256": obj.get("provenance", {}).get("apiResponseSha256")})
        for unit, count in units.items():
            state["unit_counts"][unit] = state["unit_counts"].get(unit, 0) + count
        state.update(total_number=total, next_position=next_key, values=len(seen),
                     table_updated=version or state["table_updated"],
                     missing_or_symbol_values=state["missing_or_symbol_values"] + missing,
                     status="COMPLETE" if hi == total and len(seen) == total else "PARTIAL",
                     last_error=None, checked_at_jst=datetime.now(JST).isoformat())
        state["coordinate_axes"] = {k: sorted(v) for k, v in sorted(axes.items())}
        if persist:
            write_json(manifest_path, state)

    try:
        for page in prior["pages"]:
            path = page_dir / f"{page['start']:08d}.json"
            raw = path.read_bytes()
            if digest(raw) != page["sha256"]:
                raise ValueError("Checkpoint page hash changed")
            append(json.loads(raw), raw, persist=False)
        for path in seed_pages:
            raw = path.read_bytes()
            obj = json.loads(raw)
            pos = int(obj.get("provenance", {}).get("parameters", {}).get("startPosition", 1))
            if pos < state["next_position"]:
                existing = page_dir / f"{pos:08d}.json"
                if not existing.is_file() or digest(existing.read_bytes()) != digest(raw):
                    raise ValueError("Seed conflicts with existing checkpoint")
                continue
            append(obj, raw)
        if state["status"] != "COMPLETE":
            if not app_id:
                state["last_error"] = "ESTAT_APP_ID_UNSET"
            else:
                for _ in range(max_pages):
                    obj = request_page(scope, state["next_position"], 1000, app_id, deadline)
                    raw = (json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
                    append(obj, raw)
                    if state["status"] == "COMPLETE":
                        break
    except RateLimited as exc:
        state["last_error"] = str(exc)
        state["retry_count"] += 1
    except (ValueError, KeyError, OSError, TypeError) as exc:
        state.update(status="ERROR", last_error=str(exc), retry_count=state["retry_count"] + 1)
        # Keep the previous manifest if a restored checkpoint was corrupt.
        if len(state["pages"]) < len(prior["pages"]):
            write_json(directory / "checkpoint_error.json", state)
            return state
    state["keys_fingerprint_sha256"] = digest(json.dumps(sorted(seen), ensure_ascii=False).encode())
    state["checked_at_jst"] = datetime.now(JST).isoformat()
    write_json(manifest_path, state)
    return state
