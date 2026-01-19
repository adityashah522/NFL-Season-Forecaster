import os
import random
import pandas as pd


SEASON = 2025
ROOT = os.path.dirname(__file__)
PROJECT_ROOT = os.path.dirname(ROOT)
CSV_DIR = os.path.join(PROJECT_ROOT, 'CSVFiles')


DIVISIONS = {
    'AFC_EAST': ['BUF', 'MIA', 'NE', 'NYJ'],
    'AFC_NORTH': ['BAL', 'CIN', 'CLE', 'PIT'],
    'AFC_SOUTH': ['HOU', 'IND', 'JAX', 'TEN'],
    'AFC_WEST': ['DEN', 'KC', 'LV', 'LAC'],
    'NFC_EAST': ['DAL', 'NYG', 'PHI', 'WAS'],
    'NFC_NORTH': ['GB', 'MIN', 'CHI', 'DET'],
    'NFC_SOUTH': ['TB', 'NO', 'CAR', 'ATL'],
    'NFC_WEST': ['SF', 'SEA', 'ARI', 'LA'],
}

CONFERENCES = {
    'AFC': sum([DIVISIONS[d] for d in DIVISIONS if d.startswith('AFC')], []),
    'NFC': sum([DIVISIONS[d] for d in DIVISIONS if d.startswith('NFC')], []),
}


def load_data():
    teamstats = pd.read_csv(os.path.join(CSV_DIR, 'teamstats.csv'))
    team_records = pd.read_csv(os.path.join(CSV_DIR, 'team_records.csv'))
    teamstats = teamstats[teamstats['season'] == SEASON]
    teamstats['team'] = teamstats['team'].astype(str)
    teamstats['opponent'] = teamstats['opponent'].astype(str)
    return teamstats, team_records


def team_win_pct_map(team_records):
    d = {}
    for _, r in team_records.iterrows():
        team = r['team']
        games = r['wins'] + r['losses'] + r.get('ties', 0)
        pct = r['wins'] / games if games > 0 else 0.0
        d[team] = pct
    return d


def metrics_for_team(team, teamstats, team_records_map):
    df = teamstats[teamstats['team'] == team]
    wins = int(df['win'].sum())
    games = df.shape[0]
    win_pct = wins / games if games > 0 else 0.0

    division = None
    for div, members in DIVISIONS.items():
        if team in members:
            division = div
            break

    if division is None:
        division_members = []
    else:
        division_members = DIVISIONS[division]

    div_games = df[df['opponent'].isin(division_members)]
    div_wins = int(div_games['win'].sum())
    div_games_played = div_games.shape[0]
    div_pct = div_wins / div_games_played if div_games_played > 0 else None

    conf = 'AFC' if team in CONFERENCES['AFC'] else 'NFC'
    conf_members = CONFERENCES[conf]
    conf_games = df[df['opponent'].isin(conf_members)]
    conf_wins = int(conf_games['win'].sum())
    conf_games_played = conf_games.shape[0]
    conf_pct = conf_wins / conf_games_played if conf_games_played > 0 else None

    opponents = df['opponent'].unique().tolist()

    opponent_pct_map = team_records_map
    beaten = df[df['win'] == 1]['opponent'].tolist()
    sov = sum(opponent_pct_map.get(o, 0.0) for o in beaten)

    sos = sum(opponent_pct_map.get(o, 0.0) for o in opponents)

    return {
        'team': team,
        'wins': wins,
        'games': games,
        'win_pct': win_pct,
        'division': division,
        'division_members': division_members,
        'div_wins': div_wins,
        'div_games': div_games_played,
        'div_pct': div_pct,
        'conf': conf,
        'conf_wins': conf_wins,
        'conf_games': conf_games_played,
        'conf_pct': conf_pct,
        'opponents': set(opponents),
        'sov': sov,
        'sos': sos,
    }


def head_to_head_record(team, opponents, teamstats):
    df = teamstats[(teamstats['team'] == team) & (teamstats['opponent'].isin(opponents))]
    return int(df['win'].sum())


def common_opponents_record(team, others, teamstats):
    team_opps = set(teamstats[teamstats['team'] == team]['opponent'].unique())
    other_opps = [set(teamstats[teamstats['team'] == o]['opponent'].unique()) for o in others]
    common = team_opps.intersection(*other_opps) if other_opps else set()
    if len(common) < 4:
        return None
    df = teamstats[(teamstats['team'] == team) & (teamstats['opponent'].isin(common))]
    games = df.shape[0]
    if games == 0:
        return None
    return int(df['win'].sum()) / games


def break_tie(teams, teamstats, team_records_map):
    if len(teams) <= 1:
        return teams
    
    
    metrics = {t: metrics_for_team(t, teamstats, team_records_map) for t in teams}
    h2h = {}
    for t in teams:
        other = [x for x in teams if x != t]
        total_games = teamstats[(teamstats['team'] == t) & (teamstats['opponent'].isin(other))].shape[0]
        wins = head_to_head_record(t, other, teamstats)
        h2h[t] = wins / total_games if total_games > 0 else None
    if any(v is not None for v in h2h.values()):
        maxv = max(v for v in h2h.values() if v is not None)
        winners = [t for t, v in h2h.items() if v == maxv]
        if len(winners) == 1:
            return winners + [t for t in teams if t != winners[0]]
        teams = winners
        metrics = {t: metrics[t] for t in teams}
    divs = set(metrics[t]['division'] for t in teams)
    if len(divs) == 1 and list(divs)[0] is not None:
        div_pct = {t: metrics[t]['div_pct'] if metrics[t]['div_pct'] is not None else -1 for t in teams}
        maxv = max(div_pct.values())
        winners = [t for t, v in div_pct.items() if v == maxv]
        if len(winners) == 1:
            return winners + [t for t in teams if t != winners[0]]
        teams = winners
        metrics = {t: metrics[t] for t in teams}
    conf_pct = {t: metrics[t]['conf_pct'] if metrics[t]['conf_pct'] is not None else -1 for t in teams}
    maxv = max(conf_pct.values())
    winners = [t for t, v in conf_pct.items() if v == maxv]
    if len(winners) == 1:
        return winners + [t for t in teams if t != winners[0]]
    teams = winners
    metrics = {t: metrics[t] for t in teams}
    com = {}
    for t in teams:
        others = [x for x in teams if x != t]
        val = common_opponents_record(t, others, teamstats)
        com[t] = val if val is not None else -1
    if any(v >= 0 for v in com.values()):
        maxv = max(com.values())
        winners = [t for t, v in com.items() if v == maxv]
        if len(winners) == 1:
            return winners + [t for t in teams if t != winners[0]]
        teams = winners
        metrics = {t: metrics[t] for t in teams}
    sov = {t: metrics[t]['sov'] for t in teams}
    maxv = max(sov.values())
    winners = [t for t, v in sov.items() if v == maxv]
    if len(winners) == 1:
        return winners + [t for t in teams if t != winners[0]]
    teams = winners
    sos = {t: metrics[t]['sos'] for t in teams}
    maxv = max(sos.values())
    winners = [t for t, v in sos.items() if v == maxv]
    if len(winners) == 1:
        return winners + [t for t in teams if t != winners[0]]
    teams = winners
    random.shuffle(teams)
    return teams


def determine_division_winners(teamstats, team_records_map):
    winners = {}
    for div, members in DIVISIONS.items():
        members_present = [m for m in members if teamstats[teamstats['team'] == m].shape[0] > 0]
        if not members_present:
            continue
        pcts = {}
        for m in members_present:
            df = teamstats[teamstats['team'] == m]
            games = df.shape[0]
            wins = int(df['win'].sum())
            pcts[m] = wins / games if games > 0 else 0.0

        maxv = max(pcts.values())
        tied = [t for t, v in pcts.items() if v == maxv]
        if len(tied) == 1:
            winners[div] = tied[0]
        else:
            resolved = break_tie(tied, teamstats, team_records_map)
            winners[div] = resolved[0]
    return winners


def determine_playoff_seeds(teamstats, team_records):
    team_records_map = team_win_pct_map(team_records)
    div_winners = determine_division_winners(teamstats, team_records_map)

    playoff = {'AFC': [], 'NFC': []}

    for conf in ['AFC', 'NFC']:
        conf_teams = CONFERENCES[conf]
        divs_in_conf = [d for d in DIVISIONS if d.startswith(conf)]
        winners = [div_winners.get(d) for d in divs_in_conf]
        winners = [w for w in winners if w is not None]

        pcts = {}
        for w in winners:
            df = teamstats[teamstats['team'] == w]
            games = df.shape[0]
            wins = int(df['win'].sum())
            pcts[w] = wins / games if games > 0 else 0.0

        ordered = sorted(winners, key=lambda t: (-pcts.get(t, 0), t))
        final_order = []
        seen = set()
        pct_to_teams = {}
        for t, pct in pcts.items():
            pct_to_teams.setdefault(pct, []).append(t)

        for pct in sorted(pct_to_teams.keys(), reverse=True):
            group = pct_to_teams[pct]
            if len(group) == 1:
                final_order.append(group[0])
            else:
                resolved = break_tie(group, teamstats, team_records_map)
                final_order.extend(resolved)

        seeds = final_order[:4]

        non_div = [t for t in conf_teams if t not in seeds and teamstats[teamstats['team'] == t].shape[0] > 0]
        non_pcts = {}
        for t in non_div:
            df = teamstats[teamstats['team'] == t]
            games = df.shape[0]
            wins = int(df['win'].sum())
            non_pcts[t] = wins / games if games > 0 else 0.0

        sorted_by_pct = sorted(non_pcts.items(), key=lambda x: (-x[1], x[0]))
        wildcards = []
        i = 0
        while len(wildcards) < 3 and i < len(sorted_by_pct):
            pct = sorted_by_pct[i][1]
            group = [t for t, p in sorted_by_pct if p == pct and t not in wildcards]
            if len(group) == 1:
                wildcards.append(group[0])
                i += len(group)
            else:
                resolved = break_tie(group, teamstats, team_records_map)
                for r in resolved:
                    if len(wildcards) < 3 and r not in wildcards:
                        wildcards.append(r)
                i += len(group)

        playoff[conf] = seeds + wildcards

    return playoff


def main():
    teamstats, team_records = load_data()
    playoff = determine_playoff_seeds(teamstats, team_records)

    print('Playoff seeds for season', SEASON)
    for conf in ['AFC', 'NFC']:
        print('\n' + conf + ':')
        seeds = playoff[conf]
        for i, t in enumerate(seeds, start=1):
            print(f'  Seed {i}: {t}')

    rows = []
    for conf in ['AFC', 'NFC']:
        seeds = playoff[conf]
        for i, t in enumerate(seeds, start=1):
            rows.append({'season': SEASON, 'conference': conf, 'seed': i, 'team': t})

    out_df = pd.DataFrame(rows)
    out_path = os.path.join(CSV_DIR, 'playoff_seeds.csv')
    os.makedirs(CSV_DIR, exist_ok=True)
    out_df.to_csv(out_path, index=False)
    print('\nSaved playoff seeds to', out_path)


if __name__ == '__main__':
    main()
