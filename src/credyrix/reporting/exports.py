"""Serialize approved aggregate records and protect spreadsheet text fields."""

import csv
import json
from io import BytesIO, StringIO
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from credyrix.reporting.templates import KEYS


def fields_for(table, records):
    return list(dict.fromkeys(key for row in records for key in row)) or list(
        KEYS.get(table, ("metric",))
    )


def json_bytes(value):
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False, indent=2)
        + "\n"
    ).encode()


def plain_value(value):
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True)
        if isinstance(value, (dict, list, tuple))
        else value
    )


def safe_csv(value):
    value = plain_value(value)
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def csv_files(tables):
    files = {}
    for table, records in tables.items():
        buffer = StringIO(newline="")
        writer = csv.DictWriter(buffer, fields_for(table, records), lineterminator="\n")
        writer.writeheader()
        writer.writerows(
            {key: safe_csv(value) for key, value in row.items()} for row in records
        )
        files[f"{table}.csv"] = buffer.getvalue().encode("utf-8")
    return files


def zip_bytes(files):
    output = BytesIO()
    with ZipFile(output, "w") as bundle:
        for name, content in sorted(files.items()):
            bundle.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED)
    return output.getvalue()
