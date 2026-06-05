from datetime import datetime


def parse_date(date):
    return datetime.strptime(date, "%Y-%m-%d %H:%M:%S")


def current_time():
    return datetime.now()
