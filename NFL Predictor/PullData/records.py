
import os
import pandas as pd


records = []

def func(team):
    home = team
    folder_path = "/Users/adityashah/Desktop/Projects/NFL Predictor/CSVFiles/"
    f = os.path.join(folder_path, 'teamstats.csv')
    df = pd.read_csv(f)
    df_team = df['team'].copy()
    df_teams = df[df_team == str(home)]
    df_teamz = df_teams.sort_values(by=['season', 'week'], ascending=[True, True])
    df = df_teamz.drop(columns=['home_field', 'yards_per_play', 'epa_per_play', 'turnovers', 'third_down_pct', 'red_zone_td_pct', 'sacks', 'pressure', 'penalty_yards', 'points_per_drive', 'yards_last6', 'epa_last6', 'turnovers_last6', 'win_pct_last6', 'winner_win_pct_last6', 'opp_win_pct_last6', 'sos_last6']).copy()
    df = df[df['season']==2025]

    wins = 0
    losses = 0
    ties = 0

    for i in df['is_winner']:
        if i == 1:
            wins += 1
        elif i == 0:
            losses += 1
        else:
            ties += 1
    df = pd.DataFrame([[home,wins,losses,ties]], columns=['team','wins','losses','ties'])
    df = df.fillna(0)
    records.append(df)
    return records


teams = ['ARI','ATL','BAL','BUF','CAR','CHI','CIN','CLE','DAL','DEN','DET','GB','HOU','IND','JAX','KC','LV','LAC','LA','MIA','MIN','NE','NO','NYG','NYJ','PHI','PIT','SEA','SF','TB','TEN','WAS']


for team in teams:
    func(team)

records_df = pd.concat(records, ignore_index=True)
records_df.to_csv("/Users/adityashah/Desktop/Projects/NFL Predictor/CSVFiles/team_records.csv", index=False)
print("Team records have been successfully saved")