"""将合成来源记录导入可查询的本地 SQLite 库。"""

import argparse
import json
from pathlib import Path
import sqlite3


def records(path):
    previous = 0
    with path.open(encoding="utf-8") as source:
        for number, line in enumerate(source, 1):
            record = json.loads(line)
            if (not isinstance(record, dict) or type(record.get("at")) is not int or
                    record["at"] < previous or not isinstance(record.get("kind"), str) or not record["kind"]):
                raise ValueError(f"{path.name}:{number} 缺少事件类别或观察顺序无效")
            previous = record["at"]
            yield record


def import_sources(directory, connection):
    inventory = json.loads((directory / "inventory.json").read_text("utf-8"))
    streams = {name: list(records(directory / f"{name}.jsonl"))
               for name in ("shift", "comparison")}
    with connection:
        connection.execute("CREATE TABLE inventory(name TEXT PRIMARY KEY,value TEXT NOT NULL)")
        connection.execute("""CREATE TABLE observations(
            stream TEXT, sequence INTEGER, arrival INTEGER, kind TEXT, body TEXT,
            PRIMARY KEY(stream,sequence))""")
        connection.executemany("INSERT INTO inventory VALUES(?,?)",
                               ((key, json.dumps(value, ensure_ascii=False)) for key, value in inventory.items()))
        for stream, values in streams.items():
            connection.executemany("INSERT INTO observations VALUES(?,?,?,?,?)", (
                (stream, sequence, record["at"], record["kind"], json.dumps(record, ensure_ascii=False))
                for sequence, record in enumerate(values, 1)
            ))


def main():
    parser = argparse.ArgumentParser(description="导入并浏览合成数据库观测资料")
    parser.add_argument("directory", type=Path, help="数据来源目录")
    parser.add_argument("--database", default=":memory:", help="新的 SQLite 文件，可省略以使用内存")
    args = parser.parse_args()
    database = sqlite3.connect(args.database)
    try:
        import_sources(args.directory, database)
        print(json.dumps(dict(database.execute(
            "SELECT stream, count(*) FROM observations GROUP BY stream ORDER BY stream"))))
        print(database.execute("PRAGMA integrity_check").fetchone()[0])
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.exit(2, f"导入失败：{error}\n")
    finally:
        database.close()


if __name__ == "__main__":
    main()
