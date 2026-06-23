import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine


def get_teams(engine: Engine) -> pd.DataFrame:
    query = text(
        """
        SELECT team_id, team_name, founded_year
        FROM teams
        ORDER BY team_name
        """
    )
    return pd.read_sql(query, engine)


def get_players(engine: Engine, team_id: int) -> pd.DataFrame:
    query = text(
        """
        SELECT
            player_id,
            player_name,
            back_number,
            birth_year,
            position
        FROM players
        WHERE team_id = :team_id
        ORDER BY
            FIELD(position, '투수', '포수', '내야수', '외야수'),
            back_number,
            player_name
        """
    )
    return pd.read_sql(query, engine, params={"team_id": team_id})


def get_player_games(engine: Engine, player_id: int) -> pd.DataFrame:
    query = text(
        """
        SELECT
            m.match_id,
            m.match_date,
            away.team_name AS away_team,
            home.team_name AS home_team,
            m.away_final_score,
            m.home_final_score,
            s.stadium_name,
            ml.batting_order,
            ml.starting_position,
            CASE WHEN ml.is_starter = 1 THEN '선발' ELSE '교체' END AS appearance_type
        FROM match_lineups AS ml
        JOIN matches AS m ON m.match_id = ml.match_id
        JOIN teams AS away ON away.team_id = m.away_team_id
        JOIN teams AS home ON home.team_id = m.home_team_id
        JOIN stadiums AS s ON s.stadium_id = m.stadium_id
        WHERE ml.player_id = :player_id
        ORDER BY m.match_date DESC, m.match_id DESC
        """
    )
    return pd.read_sql(query, engine, params={"player_id": player_id})


def get_inning_scores(engine: Engine, match_id: int) -> pd.DataFrame:
    query = text(
        """
        SELECT inning, away_score, home_score
        FROM inning_scores
        WHERE match_id = :match_id
        ORDER BY inning
        """
    )
    return pd.read_sql(query, engine, params={"match_id": match_id})

