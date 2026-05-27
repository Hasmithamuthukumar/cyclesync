import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def pain_chart(df):
    df = df.copy()
    df["start_date"] = pd.to_datetime(df["start_date"])
    df["pain_level"] = pd.to_numeric(df["pain_level"], errors="coerce")
    fig = px.line(df, x="start_date", y="pain_level",
                  markers=True, color_discrete_sequence=["#e91e8c"])
    fig.update_layout(xaxis_title="Date", yaxis_title="Pain Level",
                      yaxis=dict(range=[0, 10]),
                      plot_bgcolor="white", paper_bgcolor="white")
    return fig

def mood_chart(df):
    mood_counts = df["mood"].value_counts().reset_index()
    mood_counts.columns = ["Mood", "Count"]
    fig = px.pie(mood_counts, names="Mood", values="Count",
                 color_discrete_sequence=px.colors.sequential.RdPu)
    fig.update_layout(paper_bgcolor="white")
    return fig

def symptoms_chart(df):
    all_symptoms = []
    for s in df["symptoms"].dropna():
        if s != "None":
            all_symptoms.extend([x.strip() for x in s.split(",")])
    if not all_symptoms:
        return None
    sym_df = pd.Series(all_symptoms).value_counts().reset_index()
    sym_df.columns = ["Symptom", "Count"]
    fig = px.bar(sym_df, x="Symptom", y="Count",
                 color="Count", color_continuous_scale="RdPu")
    fig.update_layout(plot_bgcolor="white", paper_bgcolor="white")
    return fig

def cycle_length_chart(df):
    df = df.copy()
    cycle_df = df[df["cycle_length"].notna()].copy()
    cycle_df["cycle_length"] = pd.to_numeric(cycle_df["cycle_length"])
    cycle_df["start_date"] = pd.to_datetime(cycle_df["start_date"])
    fig = px.bar(cycle_df, x="start_date", y="cycle_length",
                 color_discrete_sequence=["#ad1457"])
    fig.update_layout(xaxis_title="Cycle Start Date",
                      yaxis_title="Cycle Length (days)",
                      plot_bgcolor="white", paper_bgcolor="white")
    return fig

def period_days_chart(df):
    df = df.copy()
    df["start_date"] = pd.to_datetime(df["start_date"])
    fig = px.bar(df, x="start_date", y="period_days",
                 color_discrete_sequence=["#f06292"])
    fig.update_layout(xaxis_title="Cycle Start Date",
                      yaxis_title="Period Days",
                      plot_bgcolor="white", paper_bgcolor="white")
    return fig