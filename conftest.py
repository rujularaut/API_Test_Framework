import pytest
from db_logger import init_log_db

def pytest_configure(config):
    init_log_db()