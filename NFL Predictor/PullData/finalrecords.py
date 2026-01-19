import pandas as pd
import os

f = pd.read_csv(os.path.join(os.getcwd(), 'CSVFiles', 'simulated_season_results.csv'))

final_records = {}

for team in f['home_team'].unique():
    record = f['updated_home_record']
    final_records[team] = record[f['home_team'] == team].iloc[-1]

for team in f['away_team'].unique():
    if team in final_records:
        continue
    else:
        record = f['updated_away_record']
        final_records[team] = record[f['away_team'] == team].iloc[-1]

records_df = pd.DataFrame(list(final_records.items()), columns=['team', 'final_record'])
records_df.to_csv(os.path.join(os.getcwd(), 'CSVFiles', 'full_records.csv'), index=False)