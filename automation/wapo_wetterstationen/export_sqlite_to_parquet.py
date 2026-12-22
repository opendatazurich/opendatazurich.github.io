#!/usr/bin/env python3
"""Export data from SQLite db to parquet

Usage:
  export_sqlite_to_parquet.py --file <path-to-file> --database <path-to-db>
  export_sqlite_to_parquet.py (-h | --help)
  export_sqlite_to_parquet.py --version

Options:
  -h, --help                   Show this screen.
  --version                    Show version.
  -d, --database <path-to-db>  Path to SQLite database file
  -f, --file <path-to-file>    Path to parquet file

"""

import sqlite3
import sys
import traceback

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from docopt import docopt

arguments = docopt(__doc__, version='Export data from SQLite db to parquet 2.0')

FLOAT_COLUMNS = [
    'air_temperature',
    'water_temperature',
    'wind_gust_max_10min',
    'wind_speed_avg_10min',
    'windchill',
    'barometric_pressure_qfe',
    'precipitation',
    'dew_point',
    'global_radiation',
    'humidity',
    'water_level',
]
INT_COLUMNS = [
    'wind_force_avg_10min',  # Beaufort 0-12
    'wind_direction',  # Grad 0-360
]
TIMESTAMP_COLUMNS = ['timestamp_utc', 'timestamp_cet']

# 50'000 Zeilen pro Row Group = knapp ein Jahr 10-Minuten-Werte.
# Tools wie DuckDB oder Polars koennen so bei Zeitfiltern Teile der Datei ueberspringen.
ROW_GROUP_SIZE = 50_000


def to_number(series, dtype):
    # in SQLite sind alle Werte Text, fehlende Werte leere Strings -> NULL.
    # Nicht-numerische Werte fuehren bewusst zum Abbruch statt still als Text exportiert zu werden.
    return pd.to_numeric(series.where(series != '')).astype(dtype)


conn = None
try:
    conn = sqlite3.connect(arguments['--database'])
    df = pd.read_sql_query('select * from data order by timestamp_utc asc;', con=conn)

    for col in FLOAT_COLUMNS:
        df[col] = to_number(df[col], 'float64')
    for col in INT_COLUMNS:
        df[col] = to_number(df[col], 'Int64')

    # timestamp_utc: Zeitpunkt in UTC.
    # timestamp_cet: derselbe Zeitpunkt mit Zeitzone Europe/Zurich (MEZ/MESZ). Parquet speichert ihn
    # intern in UTC; die Zeitzone steht in den Arrow-Metadaten und wird z.B. von pandas/pyarrow ausgewertet.
    df['timestamp_utc'] = pd.to_datetime(df['timestamp_utc'], utc=True)
    df['timestamp_cet'] = df['timestamp_utc'].dt.tz_convert('Europe/Zurich')

    table = pa.Table.from_pandas(df, preserve_index=False)
    pq.write_table(
        table,
        arguments['--file'],
        row_group_size=ROW_GROUP_SIZE,
        compression='zstd',
        # Die Zeitstempel steigen gleichmaessig an: Delta-Encoding statt Dictionary
        # macht diese beiden Spalten (sonst ~60% der Datei) fast verschwindend klein.
        use_dictionary=[c for c in table.column_names if c not in TIMESTAMP_COLUMNS],
        column_encoding={c: 'DELTA_BINARY_PACKED' for c in TIMESTAMP_COLUMNS},
    )

except Exception as e:
    print("Error: %s" % e, file=sys.stderr)
    print(traceback.format_exc(), file=sys.stderr)
    sys.exit(1)
finally:
    if conn is not None:
        conn.close()
