# 1. Install packages if not already installed
packages <- c("tidyverse", "ggrepel", "nflreadr", "nflplotR", "zoo")
installed <- packages %in% rownames(installed.packages())
if (any(!installed)) install.packages(packages[!installed])

library(dplyr)
library(zoo)
library(purrr)
library(tidyr)
library(nflreadr)
library(readr)

# 2. Load schedules and play-by-play data
seasons <- 2020:2025
schedules <- map_df(seasons, ~ nflreadr::load_schedules(.x))
pbp_data   <- map_df(seasons, ~ nflreadr::load_pbp(.x))

# Compute final game scores and winners from pbp data early so `win` can be
# derived before rolling calculations.
game_scores <- pbp_data %>%
  group_by(game_id, home_team, away_team) %>%
  summarise(
    final_home = max(home_score, na.rm = TRUE),
    final_away = max(away_score, na.rm = TRUE),
    .groups = "drop"
  ) %>%
  mutate(
    winner = case_when(
      final_home > final_away ~ home_team,
      final_away > final_home ~ away_team,
      TRUE ~ NA_character_
    )
  )

# 3. Summarize raw stats per team per game
team_game_stats <- pbp_data %>%
  group_by(game_id, posteam) %>%
  summarise(
    yards_per_play    = mean(yards_gained, na.rm = TRUE),
    epa_per_play      = mean(epa, na.rm = TRUE),
    turnovers         = sum(interception, na.rm = TRUE) + sum(fumble_lost, na.rm = TRUE),
    third_down_pct    = mean(third_down_converted, na.rm = TRUE),
    red_zone_td_pct   = mean(ifelse(yardline_100 <= 20 & td_team == posteam, 1, 0), na.rm = TRUE),
    sacks             = sum(sack, na.rm = TRUE),
    pressure          = sum(qb_hit, na.rm = TRUE),
    penalty_yards     = sum(penalty_yards, na.rm = TRUE),
    points_per_drive  = sum(drive_ended_with_score, na.rm = TRUE) / max(drive, na.rm = TRUE),
    win               = max(result == "W")
  ) %>%
  rename(team = posteam) %>%
  ungroup()


# 4. Create table with one row per team per game and assign opponent
team_rows <-
  schedules %>%
  select(game_id, season, week, home_team, away_team) %>%
  transmute(game_id, season, week,
            team = home_team,
            opponent = away_team,
            home_field = 1) %>%
  bind_rows(
    schedules %>%
    select(game_id, season, week, home_team, away_team) %>%
    transmute(game_id, season, week,
              team = away_team,
              opponent = home_team,
              home_field = 0)
  )

# 5. Merge the raw stats
team_stats <- team_rows %>%
  left_join(team_game_stats, by = c("game_id", "team")) %>%
  # attach game winner under a different name to avoid later column collisions
  left_join(game_scores %>% select(game_id, winner) %>% rename(game_winner = winner), by = "game_id") %>%
  mutate(
    win = case_when(
      team == game_winner ~ 1,
      is.na(game_winner)  ~ 0.5,
      TRUE                ~ 0
    )
  )


# 6. Compute rolling last-6 stats
team_stats <- team_stats %>%
  group_by(team, season) %>%
  arrange(season, week) %>%
  mutate(
    yards_last6      = rollapplyr(yards_per_play, 6, mean, fill = NA, partial = TRUE),
    epa_last6        = rollapplyr(epa_per_play, 6, mean, fill = NA, partial = TRUE),
    turnovers_last6  = rollapplyr(turnovers, 6, mean, fill = NA, partial = TRUE),
    win_pct_last6    = rollapplyr(win, 6, mean, fill = NA, partial = TRUE)
  ) %>%
  ungroup()

# 7. Fill NAs from previous season
team_stats <- team_stats %>%
  group_by(team) %>%
  arrange(season, week) %>%
  mutate(across(c(yards_last6, epa_last6, turnovers_last6, win_pct_last6),
                ~ifelse(is.na(.), lag(., 1), .))) %>%
  ungroup()

# 7b. Determine game winners from play-by-play final scores and attach winner's last-6 win pct
# Compute final scores per game from `pbp_data`
game_scores <- pbp_data %>%
  group_by(game_id, home_team, away_team) %>%
  summarise(
    final_home = max(home_score, na.rm = TRUE),
    final_away = max(away_score, na.rm = TRUE),
    .groups = "drop"
  ) %>%
  mutate(
    winner = case_when(
      final_home > final_away ~ home_team,
      final_away > final_home ~ away_team,
      TRUE ~ NA_character_
    )
  )

# Attach winner's last-6 win pct from `team_stats`
winner_stats <- team_stats %>%
  select(game_id, team, win_pct_last6) %>%
  rename(winner = team, winner_win_pct_last6 = win_pct_last6)

game_scores <- game_scores %>%
  left_join(winner_stats, by = c("game_id", "winner"))

team_stats <- team_stats %>%
  left_join(game_scores %>% select(game_id, winner, winner_win_pct_last6), by = "game_id") %>%
  mutate(
    # flag winning team (ties are not winners)
    is_winner = ifelse(team == winner, 1, 0),
    # when the game is a tie (winner is NA), treat winner_win_pct_last6 as 0.5
    winner_win_pct_last6 = ifelse(is.na(winner) & is.na(winner_win_pct_last6), 0.5, winner_win_pct_last6)
  )

# 8. Compute Strength-of-Schedule (SoS) as avg last6_win_pct of last 6 opponents
team_stats <- team_stats %>%
  left_join(
    team_stats %>% select(team, season, week, win_pct_last6) %>%
      rename(opponent = team, opp_win_pct_last6 = win_pct_last6),
    by = c("opponent", "season", "week")
  ) %>%
  group_by(team, season) %>%
  arrange(season, week) %>%
  mutate(
    sos_last6 = rollapplyr(opp_win_pct_last6, 6, mean, fill = NA, partial = TRUE)
  ) %>%
  ungroup()

# 9. Export CSV
write_csv(team_stats, "/Users/adityashah/Desktop/Projects/NFL Predictor/CSVFiles/teamstats.csv")

# 10. Display head
head(team_stats)

# 11. Print a readable sample for seasons 2020+
cat("\nSample games (season >= 2020):\n")
print(
  team_stats %>%
    filter(season >= 2020) %>%
    select(game_id, season, week, team, opponent, winner, winner_win_pct_last6, win_pct_last6, opp_win_pct_last6, sos_last6) %>%
    slice_head(n = 20)
)

cat("\nSample games (season >= 2020, week >= 6, sos_last6 non-NA):\n")
print(
  team_stats %>%
    filter(season >= 2020, week >= 6, !is.na(sos_last6)) %>%
    select(game_id, season, week, team, opponent, winner, winner_win_pct_last6, win_pct_last6, opp_win_pct_last6, sos_last6) %>%
    slice_head(n = 20)
)
