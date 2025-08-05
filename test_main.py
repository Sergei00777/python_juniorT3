import pytest
import json
import os
from datetime import datetime
from main import LogAnalyzer


@pytest.fixture
def sample_logs():
    return [
        {"url": "/api/users", "response_time": 0.12, "timestamp": "2025-01-01T00:00:00+00:00"},
        {"url": "/api/products", "response_time": 0.23, "timestamp": "2025-01-01T00:00:00+00:00"},
        {"url": "/api/users", "response_time": 0.15, "timestamp": "2025-01-01T00:00:00+00:00"}
    ]


@pytest.fixture
def log_file(sample_logs):
    # Создаем временный файл с явным закрытием
    import tempfile
    fd, path = tempfile.mkstemp()
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            for log in sample_logs:
                f.write(json.dumps(log) + '\n')
        yield path
    finally:
        os.remove(path)


def test_log_analyzer_initialization(log_file, sample_logs):
    analyzer = LogAnalyzer([log_file])
    assert len(analyzer.logs) == 3
    assert analyzer.logs[0]['url'] == '/api/users'


def test_average_report_generation(sample_logs):
    analyzer = LogAnalyzer([])
    analyzer.logs = sample_logs
    report = analyzer._generate_average_report()

    assert len(report) == 2
    assert report[0]['endpoint'] == '/api/products'
    assert report[0]['count'] == 1
    assert report[0]['avg_time'] == 0.23
    assert report[1]['endpoint'] == '/api/users'
    assert report[1]['count'] == 2
    assert report[1]['avg_time'] == 0.135


def test_date_filtering():
    logs = [
        {"url": "/api/test", "response_time": 1.0, "timestamp": "2025-06-22T00:00:00+00:00"},
        {"url": "/api/test", "response_time": 2.0, "timestamp": "2025-06-23T00:00:00+00:00"}
    ]
    analyzer = LogAnalyzer([], date_filter="2025-06-22")
    filtered = analyzer._filter_by_date(logs, "2025-06-22")
    assert len(filtered) == 1
    assert filtered[0]['response_time'] == 1.0
    assert filtered[0]['timestamp'] == "2025-06-22T00:00:00+00:00"


def test_user_agents_report():
    logs = [
        {"url": "/api/test", "response_time": 1.0, "timestamp": "2025-01-01T00:00:00+00:00",
         "http_user_agent": "Chrome"},
        {"url": "/api/test", "response_time": 1.0, "timestamp": "2025-01-01T00:00:00+00:00",
         "http_user_agent": "Firefox"},
        {"url": "/api/test", "response_time": 1.0, "timestamp": "2025-01-01T00:00:00+00:00",
         "http_user_agent": "Chrome"}
    ]
    analyzer = LogAnalyzer([])
    analyzer.logs = logs
    report = analyzer._generate_user_agents_report()
    assert len(report) == 2
    assert report[0]['user_agent'] == 'Chrome'
    assert report[0]['count'] == 2
    assert report[1]['user_agent'] == 'Firefox'
    assert report[1]['count'] == 1