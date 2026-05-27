import pandas as pd
import os

DATA_FILE = "period_data.csv"

def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    return pd.DataFrame(columns=[
        "start_date", "end_date", "cycle_length", "period_days"
    ])

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

def add_entry(new_start, new_end):
    df = load_data()
    if len(df) > 0:
        df["start_date"] = pd.to_datetime(df["start_date"])
        last = df["start_date"].max()
        cycle_length = (pd.Timestamp(new_start) - last).days
    else:
        cycle_length = None
    period_days = (new_end - new_start).days + 1
    new_row = pd.DataFrame([{
        "start_date": str(new_start),
        "end_date": str(new_end),
        "cycle_length": cycle_length,
        "period_days": period_days
    }])
    df = pd.concat([df, new_row], ignore_index=True)
    save_data(df)

def is_setup_done():
    return os.path.exists(DATA_FILE) and len(load_data()) >= 1

def reset_data():
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)