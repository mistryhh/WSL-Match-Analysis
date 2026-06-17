import pandas as pd
from statsbombpy import sb
import streamlit as st

@st.cache_data
def load_match_events(match_id: int) -> pd.DataFrame:
    """
    Fetches raw event-level data for a specific match from StatsBomb.
    Cached via Streamlit to ensure fast client-side performance.
    """
    try:
        events = sb.events(match_id=match_id)
        return events
    except Exception as e:
        raise RuntimeError(f"Error fetching Statsbomb data: {e}")