"""Парсер логов запросов. Используются только str и dict."""

import argparse
import sys

DEFAULT_FORMAT = '{ip} {ident} [{time}] "{method} {path} {protocol}" {status} {size} {agent}'
REQUIRED = ("ip", "path", "status", "size")


def compile_format(template):
    """Делит шаблон на префикс и пары (имя поля, разделитель после него)."""
    prefix, found, rest = template.partition("{")
    parts = []
    while found:
        name, closed, rest = rest.partition("}")
        separator, found, rest = rest.partition("{")
        if not closed or (found and not separator):
            raise ValueError("незакрытая скобка или поля без разделителя")
        parts.append((name, separator))

    names = [name for name, _ in parts]
    missing = [name for name in REQUIRED if name not in names]
    if missing:
        raise ValueError("в шаблоне нет полей: " + ", ".join(missing))
    return prefix, parts


def parse_line(line, prefix, parts):
    """Возвращает словарь полей или None, если строка не подходит под формат."""
    if not line.startswith(prefix):
        return None
    position = len(prefix)
    record = {}

    for name, separator in parts:
        if separator:
            end = line.find(separator, position)
            if end == -1:
                return None
        else:  # последнее поле забирает остаток строки
            end = len(line)
        record[name] = line[position:end]
        position = end + len(separator)

    if position != len(line):
        return None
    if not record["ip"] or not record["path"] or not record["status"].isdecimal():
        return None
    if record["size"] != "-" and not record["size"].isdecimal():
        return None
    return record


def collect_stats(lines, prefix, parts):
    """Один проход по логу: три словаря-счётчика и сумма байтов."""
    stats = {"ip": {}, "status": {}, "path": {}, "bytes": 0, "total": 0, "skipped": 0}

    for line in lines:
        line = line.strip()
        if not line:
            continue
        record = parse_line(line, prefix, parts)
        if record is None:
            stats["skipped"] += 1
            continue

        for field in ("ip", "status", "path"):
            key = record[field]
            stats[field][key] = stats[field].get(key, 0) + 1
        if record["size"] != "-":
            stats["bytes"] += int(record["size"])
        stats["total"] += 1

    return stats


def top(counts, limit=None):
    return sorted(counts.items(), key=lambda pair: pair[1], reverse=True)[:limit]


def plural(count):
    if count % 10 == 1 and count % 100 != 11:
        return "запрос"
    if count % 10 in (2, 3, 4) and count % 100 not in (12, 13, 14):
        return "запроса"
    return "запросов"


def build_report(stats):
    total = stats["total"]

    def with_share(key, count):
        return f"{key} — {count} {plural(count)} ({count / total:.1%})"

    lines = ["Топ-5 IP-адресов:"]
    lines += [with_share(ip, n) for ip, n in top(stats["ip"], 5)]
    lines += ["", "Статус-коды:"]
    lines += [with_share(code, n) for code, n in top(stats["status"])]
    lines += ["", "Самые популярные пути:"]
    lines += [f"{path} — {n} {plural(n)}" for path, n in top(stats["path"], 3)]
    lines += ["", f"Общий размер ответа: {stats['bytes']} байт"]
    return "\n".join(lines)


def main():
    cli = argparse.ArgumentParser(description="Статистика по логам запросов")
    cli.add_argument("file", nargs="?", default="logs.txt")
    cli.add_argument("--text", help="строка с логами вместо файла")
    cli.add_argument("--format", default=DEFAULT_FORMAT, help="шаблон строки лога")
    args = cli.parse_args()

    try:
        prefix, parts = compile_format(args.format)
        if args.text is not None:
            stats = collect_stats(args.text.splitlines(), prefix, parts)
        else:
            with open(args.file, encoding="utf-8") as log:
                stats = collect_stats(log, prefix, parts)
    except (OSError, ValueError) as error:
        sys.exit(f"Ошибка: {error}")

    if stats["skipped"]:
        print(f"Пропущено некорректных строк: {stats['skipped']}", file=sys.stderr)
    if not stats["total"]:
        sys.exit("Нет записей для анализа")
    print(build_report(stats))


if __name__ == "__main__":
    main()
