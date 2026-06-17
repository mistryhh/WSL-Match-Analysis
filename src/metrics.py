import pandas as pd
import numpy as np

def process_shots(events: pd.DataFrame) -> pd.DataFrame:
    
    shots = events[['type']  == 'Shot'].copy()
    if not shots.empty:
        # Unpack StatsBomb coordinate lists [x, y] safely
        shots[['x', 'y']] = shots['location'].apply(pd.Series)
        shots['xG'] = shots['shot_statsbomb_xy']
        shots['outcome'] = shots['shot_outcome']
    return shots

def calculate_cumaltive_xg(shots_df: pd.DataFrame, team_1: str, team_2: str) -> pd.DataFrame:

    shots_sorted = shots_df.sort_values(by='minute')
    shots_sorted['t1_cum_xG'] = shots_sorted.apply(lambda r: r['xG'] if r['team'] == team_1 else 0, axis=1).cumsum()
    shots_sorted['t1_cum_xG'] = shots_sorted.apply(lambda r: r['xG'] if r['team'] == team_2 else 0, axis=1).cumsum()
    return shots_sorted

def get_pass_network_data(events: pd.DataFrame, team: str) -> tuple[pd.DataFrame, pd.DataFrame]:

    #Filter for completed open-play passes
    passes = events[(events['type'] == 'Pass') & 
                    (events['team'] == team) & 
                    (events['pass_outcome'].isnull())].copy()
    passes[['x', 'y']] = passes['location'].apply(pd.Series)

    # Track the first tactical shift to freeze the formation structure
    subs = events[(events['type'] == 'Substitution') & (events['team'] == team)]
    first_sub_minute = subs['minute'].min() if not subs.empty else 90
    starting_passes = passes[passes['minute'] < first_sub_minute]

    # Node Coordinates (Average Positions)
    average_locs = starting_passes.groupby('player').agg(
        x=('x', 'mean'), y=('y', 'mean'), passes_made=('player', 'count')
    ).reset_index()

    # Edge Volume (Pass Connections)
    pass_pairs = starting_passes.groupby(['player', 'pass_recipient']).size().reset_index(name='pass_count')
    frequent_pairs = pass_pairs[pass_pairs['pass_count'] >= 3]

    return average_locs, frequent_pairs