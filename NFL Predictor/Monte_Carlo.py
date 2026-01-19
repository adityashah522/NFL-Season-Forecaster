from tensorflow import keras
import os
import pandas as pd
import numpy as np
from tqdm import tqdm


model_dir = os.path.join(os.getcwd(), 'ML', 'win_model.keras')

model = keras.models.load_model(model_dir)


regular_season_record=[]

game_result = {}
features_num = ['yards_per_play', 
                'epa_per_play', 
                'turnovers',
                'third_down_pct', 
                'red_zone_td_pct',
                'sacks',
                'pressure',
                'penalty_yards', 
                'points_per_drive', 
                'yards_last6' ,
                'epa_last6' ,
                'turnovers_last6' ,
                'win_pct_last6' ,
                'winner_win_pct_last6' ,
                'opp_win_pct_last6' ,
                'sos_last6' , 
                'home_field'
                ]

desired_home = ['yards_per_play', 
                'epa_per_play', 
                'turnovers',
                'third_down_pct', 
                'red_zone_td_pct',
                'sacks',
                'pressure',
                'penalty_yards', 
                'points_per_drive', 
                'yards_last6' ,
                'epa_last6' ,
                'turnovers_last6' ,
                'win_pct_last6' ,
                'winner_win_pct_last6',
                ]

desired_away = ['opp_win_pct_last6',
                'sos_last6' , ]

baseline = {}

bucket_fixed = ['home_field',]

bucket_low = ['win_pct_last6',
              'winner_win_pct_last6',
              'opp_win_pct_last6',
              'sos_last6',
              'yards_last6' ,
              'epa_last6'
              ]

bucket_high = ['yards_per_play',
                'epa_per_play',
                'turnovers',
                'turnovers_last6' ,
                'third_down_pct', 
                'red_zone_td_pct',
                'sacks',
                'pressure',
                'penalty_yards', 
                'points_per_drive',
               ]

n_simulations = 10000
results = []

feature_importance = {'yards_per_play': 3.501339262268477e-05, 
                      'epa_per_play': 0.0008228147266330366, 
                      'turnovers': 0.00042016071147221723, 
                      'third_down_pct': 1.7506696311397896e-05, 
                      'red_zone_td_pct': 8.753348155676743e-05, 
                      'sacks': 0.000297613837292765, 
                      'pressure': 0.00010504017786805431, 
                      'penalty_yards': 0.00019257365942471072, 
                      'points_per_drive': -1.7506696311286873e-05, 
                      'yards_last6': 0.00017506696311342385, 
                      'epa_last6': 0.0006652544598308996, 
                      'turnovers_last6': 7.002678524536954e-05, 
                      'win_pct_last6': 0.12485775809247046, 
                      'winner_win_pct_last6': 0.3346404999912467, 
                      'opp_win_pct_last6': 0.11148264211060743, 
                      'sos_last6': 0.004079060240541943, 
                      'home_field': 0.00019257365942482174}


def team_setup(home_team,away_team):
    global home,away, X_home, X_away, baseline_home, baseline_away
    home = str(home_team)
    away = str(away_team)
    f = os.path.join(os.getcwd(),'CSVFiles', 'teamstats.csv')

    df = pd.read_csv(f)

    df_team = df['team'].copy()
    df_away = df[df_team == str(away)]
    df_home = df[df_team == str(home)]

    df_away = df_away.sort_values(by=['season', 'week'], ascending=[True, True])
    df_home = df_home.sort_values(by=['season', 'week'], ascending=[True, True])


    X_away = df_away.drop(columns=['game_id', 'season', 'week', 'team', 'opponent', 'game_winner', 'winner','is_winner','win']).copy()
    X_home = df_home.drop(columns=['game_id', 'season', 'week', 'team', 'opponent', 'game_winner', 'winner','is_winner','win']).copy()

    baseline_away = {}
    baseline_home = {}

    return X_home, X_away, baseline_home, baseline_away


def update():
    for i in range(0,len(features_num)):
        item = str(features_num[i])
        # print(item)
        X_away[item] = X_away[item].astype(float)
        baseline_away[item] = np.mean(X_away[item])
    for i in range(0,len(features_num)):
        item = str(features_num[i])
        # print(item)
        X_home[item] = X_home[item].astype(float)
        baseline_home[item] = np.mean(X_home[item])


    for item in desired_home:
        if item in baseline_home:
            baseline[item] = baseline_home[item] 
    for item in desired_away:
        if item in baseline_away:
            baseline[item] = baseline_away[item]

    baseline['home_field'] = 1

    return baseline_home, baseline_away, baseline




def baseline_montecarlo():
    results = []
    for n in range(n_simulations):
        home_feat = baseline_home.copy()
        away_feat = baseline_away.copy()

        home_feat['home_field'] = 1
        away_feat['home_field'] = 0

        model_input = []
        for features in features_num:
            model_input.append(home_feat[features])
            model_input.append(away_feat[features])
        model_input = np.array([home_feat[feature] for feature in features_num]).reshape(1, -1)
        win_prob = model.predict(model_input).flatten()[0]
        results.append(win_prob)


    results = 100*np.array(results)
    print("Mean Home Probability : ", np.mean(results), "%")
    print("Mean Away Probability : ", 100 - np.mean(results), "%")





def preb(feature, baseline_dict, scaling):
    base = baseline_dict[feature]
    imp = abs(feature_importance.get(feature, 0.0))

    sigma_imp = imp * scaling
    sigma_base = 0.08 * abs(base)  

    sigma = max(sigma_imp, sigma_base)

    draw = np.random.normal(base, sigma)

    return draw







def montecarlo():
    results = []

    bucket_low_scale  = 0.25
    bucket_high_scale = 0.5


    for _ in tqdm(range(n_simulations), desc="MC sims", ncols=120, leave=False):

        home_feat = baseline_home.copy()
        away_feat = baseline_away.copy()
        home_feat['home_field'] = 1
        away_feat['home_field'] = 0   


        model_input = []

        for feature in home_feat:
            if feature in bucket_fixed:
                continue
            elif feature in bucket_low:
                home_feat[feature] = preb(feature, baseline_home, bucket_low_scale)
            elif feature in bucket_high:
                home_feat[feature] = preb(feature, baseline_home, bucket_high_scale)
        for feature in away_feat:
            if feature in bucket_fixed:
                continue
            elif feature in bucket_low:
                away_feat[feature] = preb(feature, baseline_away, bucket_low_scale)
            elif feature in bucket_high:
                away_feat[feature] = preb(feature, baseline_away, bucket_high_scale)

        model_input = np.array([home_feat[f] for f in features_num]).reshape(1, -1)

        wp = model.predict(model_input, verbose=0)[0][0]
        p = 0.5 + 0.65 * (wp - 0.5)
        p = np.clip(p, 0.15, 0.85)
        results.append(p)

    return np.array(results)


def outcome():
    global game_result
    results = montecarlo()
    results = np.array(results)
    home_prob = np.mean(results) * 100
    away_prob = (1 - np.mean(results)) * 100
    stdev = results.std()
    f = os.path.join(os.getcwd(), 'CSVFiles', 'team_records.csv')
    records_df = pd.read_csv(f)
    records_df = records_df.set_index('team')
    homewins = records_df.loc[home, 'wins']
    awaywins = records_df.loc[away, 'wins']
    homelosses = records_df.loc[home, 'losses']
    awaylosses = records_df.loc[away, 'losses']
    hometies = records_df.loc[home, 'ties']
    awayties = records_df.loc[away, 'ties']
    home_record = f"{homewins}-{homelosses}-{hometies}"
    away_record = f"{awaywins}-{awaylosses}-{awayties}"
    game_result = {
        'home_team': home,
        'away_team': away,
        'winner': 'NA',
        'loser': 'NA',
        'home_win_prob': round(home_prob, 2),
        'away_win_prob': round(away_prob, 2),
        'updated_home_record': home_record,
        'updated_away_record': away_record
    }
    if home_prob > away_prob:
        game_result['winner'] = home
        game_result['loser'] = away
        homewins += 1
        home_record = f"{homewins}-{homelosses}-{hometies}"
        game_result['updated_home_record'] = home_record
        awaylosses += 1
        away_record = f"{awaywins}-{awaylosses}-{awayties}"
        game_result['updated_away_record'] = away_record
    else:
        game_result['winner'] = away
        game_result['loser'] = home
        awaywins += 1
        away_record = f"{awaywins}-{awaylosses}-{awayties}"
        game_result['updated_away_record'] = away_record
        homelosses += 1
        home_record = f"{homewins}-{homelosses}-{hometies}"
        game_result['updated_home_record'] = home_record
    regular_season_record.append(game_result)
    return game_result




regular_season_record = []


def simulate_remaining_schedule(schedule_path=None):
    global regular_season_record
    regular_season_record = []
    if schedule_path is None:
        schedule_path = os.path.join(os.getcwd(), 'CSVFiles', 'remaining_schedule.csv')

    remaining_schedule = pd.read_csv(schedule_path)
    total_games = len(remaining_schedule)

    for _, row in tqdm(remaining_schedule.iterrows(), total=total_games, desc="Simulating games", ncols=120):
        home = row['home_team']
        away = row['away_team']

        tqdm.write(f"Playing: {away} @ {home}")

        team_setup(home, away)
        update()
        outcome()

    record_df = pd.DataFrame(regular_season_record)
    record_df.to_csv(os.path.join(os.getcwd(), 'CSVFiles', 'simulated_season_results.csv'), index=False)
    print("Simulation Complete. Results saved to CSV.")
    return record_df


if __name__ == "__main__":
    simulate_remaining_schedule()
