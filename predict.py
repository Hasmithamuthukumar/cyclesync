import pandas as pd
from datetime import date, timedelta

def get_averages(df):
    df = df.copy()
    df["start_date"] = pd.to_datetime(df["start_date"])
    avg_cycle = int(df["cycle_length"].dropna().astype(float).mean()) if len(df) >= 2 else 28
    avg_period = int(df["period_days"].dropna().astype(float).mean())
    return avg_cycle, avg_period

def get_next_period(df):
    avg_cycle, avg_period = get_averages(df)
    df = df.copy()
    df["start_date"] = pd.to_datetime(df["start_date"])
    last_start = df["start_date"].max()
    next_date = (last_start + timedelta(days=avg_cycle)).date()
    return next_date, avg_cycle, avg_period

def get_current_phase(df):
    df = df.copy()
    df["start_date"] = pd.to_datetime(df["start_date"])
    last_start = df["start_date"].max().date()
    avg_cycle, avg_period = get_averages(df)
    day_in_cycle = (date.today() - last_start).days + 1
    phase = detect_phase(day_in_cycle, avg_period)
    return phase, day_in_cycle

def detect_phase(day_in_cycle, period_days):
    if day_in_cycle <= period_days:
        return "menstrual"
    elif day_in_cycle <= 13:
        return "follicular"
    elif day_in_cycle <= 16:
        return "ovulation"
    else:
        return "luteal"

def get_phase_dates(df):
    df = df.copy()
    df["start_date"] = pd.to_datetime(df["start_date"])
    last_start = df["start_date"].max().date()
    avg_cycle, avg_period = get_averages(df)

    def fmt(d):
        return d.strftime("%d %b %Y")

    return {
        "menstrual": {
            "from": fmt(last_start),
            "to":   fmt(last_start + timedelta(days=avg_period - 1))
        },
        "follicular": {
            "from": fmt(last_start + timedelta(days=avg_period)),
            "to":   fmt(last_start + timedelta(days=12))
        },
        "ovulation": {
            "from": fmt(last_start + timedelta(days=13)),
            "to":   fmt(last_start + timedelta(days=15))
        },
        "luteal": {
            "from": fmt(last_start + timedelta(days=16)),
            "to":   fmt(last_start + timedelta(days=avg_cycle - 1))
        }
    }

def build_phase_map(df, months_ahead=6):
    phase_map = {}
    if len(df) < 1:
        return phase_map
    df = df.copy()
    df["start_date"] = pd.to_datetime(df["start_date"],format="mixed")
    avg_cycle, avg_period = get_averages(df)
    last_start = df["start_date"].max()
    today = pd.Timestamp(date.today())
    end_date = today + timedelta(days=months_ahead * 30)
    cycle_start = last_start
    while cycle_start < end_date:
        for d in range(avg_cycle):
            current = cycle_start + timedelta(days=d)
            if current >= today - timedelta(days=30):
                phase = detect_phase(d + 1, avg_period)
                phase_map[current.date()] = phase
        cycle_start += timedelta(days=avg_cycle)
    return phase_map