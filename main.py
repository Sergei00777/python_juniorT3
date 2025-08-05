import argparse
import json
from collections import defaultdict
from datetime import datetime
from tabulate import tabulate


class LogAnalyzer:
    """Анализатор логов с поддержкой разных форматов временных меток"""

    def __init__(self, file_paths, date_filter=None):
        self.logs = self._read_logs(file_paths)
        if date_filter:
            self.logs = self._filter_by_date(self.logs, date_filter)

    def _read_logs(self, file_paths):
        """Чтение и парсинг логов с обработкой разных форматов"""
        logs = []
        for file_path in file_paths:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            try:
                                log = json.loads(line)
                                normalized_log = self._normalize_log(log)
                                if self._validate_log(normalized_log):
                                    logs.append(normalized_log)
                            except json.JSONDecodeError:
                                continue
            except FileNotFoundError:
                print(f"⚠️ Файл не найден: {file_path}")
                continue
        return logs

    def _normalize_log(self, log):
        """Приведение разных форматов логов к единому стандарту"""
        # Обрабатываем оба варианта timestamp
        if '@timestamp' in log:
            log['timestamp'] = log['@timestamp']
        return log

    def _validate_log(self, log):
        """Проверка обязательных полей"""
        required = {
            'url': str,
            'timestamp': str,
            'response_time': (int, float)
        }
        return all(
            field in log and isinstance(log[field], type_check)
            for field, type_check in required.items()
        )

    def _filter_by_date(self, logs, date_str):
        """Фильтрация по дате с обработкой разных форматов"""
        try:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            filtered = []
            for log in logs:
                try:
                    log_date = datetime.strptime(
                        log['timestamp'],
                        '%Y-%m-%dT%H:%M:%S%z'
                    ).date()
                    if log_date == target_date:
                        filtered.append(log)
                except ValueError:
                    continue
            return filtered
        except ValueError:
            print(f"⚠️ Неверный формат даты: {date_str}. Используются все логи.")
            return logs

    def generate_report(self, report_type):
        """Генерация отчетов разных типов"""
        if report_type == 'average':
            return self._generate_average_report()
        elif report_type == 'user_agents':
            return self._generate_user_agents_report()
        raise ValueError(f"Неизвестный тип отчета: {report_type}")

    def _generate_average_report(self):
        """Отчет по среднему времени ответа"""
        stats = defaultdict(lambda: {'count': 0, 'total': 0.0})

        for log in self.logs:
            endpoint = log['url']
            time = float(log['response_time'])
            stats[endpoint]['count'] += 1
            stats[endpoint]['total'] += time

        return sorted([
            {
                'endpoint': endpoint,
                'count': data['count'],
                'avg_time': round(data['total'] / data['count'], 3)
            }
            for endpoint, data in stats.items()
        ], key=lambda x: x['endpoint'])

    def _generate_user_agents_report(self):
        """Отчет по пользовательским агентам"""
        agent_stats = defaultdict(int)

        for log in self.logs:
            agent = log.get('http_user_agent', 'Unknown')
            agent_stats[agent] += 1

        total = sum(agent_stats.values())
        return sorted([
            {
                'user_agent': agent,
                'count': count,
                'percentage': round(count / total * 100, 2)
            }
            for agent, count in agent_stats.items()
        ], key=lambda x: -x['count'])


def print_report(report_data, report_type):
    """Красивый вывод отчета"""
    if not report_data:
        print("📊 Нет данных для отчета")
        return

    if report_type == 'average':
        headers = ["Endpoint", "Requests", "Avg Time (ms)"]
        rows = [[r['endpoint'], r['count'], r['avg_time']] for r in report_data]
    else:
        headers = ["User Agent", "Requests", "Percentage"]
        rows = [[r['user_agent'], r['count'], f"{r['percentage']}%"] for r in report_data]

    print(tabulate(rows, headers=headers, tablefmt="grid"))


def parse_args():
    """Парсинг аргументов командной строки"""
    parser = argparse.ArgumentParser(
        description="Анализатор логов веб-сервера",
        epilog="Пример: python main.py --file access.log --report average"
    )
    parser.add_argument(
        '--file',
        required=True,
        nargs='+',
        help="Путь к файлам логов (можно несколько)"
    )
    parser.add_argument(
        '--report',
        choices=['average', 'user_agents'],
        default='average',
        help="Тип отчета (по умолчанию: average)"
    )
    parser.add_argument(
        '--date',
        help="Фильтр по дате в формате YYYY-MM-DD"
    )
    return parser.parse_args()


def main():
    try:
        args = parse_args()
        analyzer = LogAnalyzer(args.file, args.date)
        report = analyzer.generate_report(args.report)
        print_report(report, args.report)
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        exit(1)


if __name__ == '__main__':
    main()