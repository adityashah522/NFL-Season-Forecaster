import os
import pandas as pd
import Monte_Carlo as mc


def load_seeds(season=2025):
    path = os.path.join(os.getcwd(), "CSVFiles", "playoff_seeds.csv")
    if not os.path.exists(path):
        raise FileNotFoundError(f"playoff_seeds.csv not found at {path}")
    df = pd.read_csv(path)
    if "season" in df.columns:
        df = df[df["season"] == season]
    afc = df[df["conference"] == "AFC"].sort_values("seed")["team"].tolist()
    nfc = df[df["conference"] == "NFC"].sort_values("seed")["team"].tolist()
    return afc, nfc


def playmatchup(team1, team2):
    mc.team_setup(team1, team2)
    mc.update()
    mc.outcome()
    gr = mc.game_result
    return gr.get("winner")


def runside(seeds_list):
    if len(seeds_list) != 7:
        raise ValueError("seeds_list must contain 7 teams (1 bye + 6 wildcard/seed teams)")
    full = seeds_list.copy()
    # wildcard round: remove top seed (bye)
    round1 = full[1:]
    w1 = playmatchup(round1[0], round1[5])
    w2 = playmatchup(round1[1], round1[4])
    w3 = playmatchup(round1[2], round1[3])
    winners = [full[0], w1, w2, w3]
    # divisional round
    d1 = playmatchup(winners[0], winners[3])
    d2 = playmatchup(winners[1], winners[2])
    # conference championship
    champ = playmatchup(d1, d2)
    return champ


def championshipgame(afcchamp, nfcchamp):
    return playmatchup(afcchamp, nfcchamp)


if __name__ == "__main__":
    afc_seeds, nfc_seeds = load_seeds()

    afc_champ = runside(afc_seeds)
    nfc_champ = runside(nfc_seeds)
    print("AFC Champion:", afc_champ)
    print("NFC Champion:", nfc_champ)
    super_champ = championshipgame(afc_champ, nfc_champ)
    print("Super Bowl Champion:", super_champ)

