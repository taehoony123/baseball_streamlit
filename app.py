import pandas as pd
import streamlit as st

from db import get_engine, test_connection
from queries import get_inning_scores, get_player_games, get_players, get_teams


st.set_page_config(
    page_title="야구 데이터 통계",
    page_icon="⚾",
    layout="wide",
)


def connection_form() -> tuple[str, int, str, str, str, bool]:
    with st.sidebar:
        st.header("DB 연결")
        with st.form("connection_form"):
            host = st.text_input("호스트", value="127.0.0.1")
            port = st.number_input(
                "포트", min_value=1, max_value=65535, value=3306, step=1
            )
            user = st.text_input("사용자", value="root")
            password = st.text_input("비밀번호", type="password")
            database = st.text_input("데이터베이스", value="baseball2")
            submitted = st.form_submit_button(
                "연결하기", type="primary", use_container_width=True
            )
    return host, int(port), user, password, database, submitted


def display_player_games(engine, player: pd.Series) -> None:
    player_name = str(player["player_name"])
    games = get_player_games(engine, int(player["player_id"]))

    st.subheader(f"{player_name} 출전 경기")
    metric_columns = st.columns(4)
    metric_columns[0].metric("등번호", int(player["back_number"]))
    metric_columns[1].metric("포지션", player["position"])
    metric_columns[2].metric("출생 연도", int(player["birth_year"]))
    metric_columns[3].metric("출전 경기", len(games))

    if games.empty:
        st.info("이 선수의 출전 기록이 아직 없습니다.")
        return

    display_games = games.rename(
        columns={
            "match_date": "경기일",
            "away_team": "원정팀",
            "home_team": "홈팀",
            "away_final_score": "원정 점수",
            "home_final_score": "홈 점수",
            "stadium_name": "구장",
            "batting_order": "타순",
            "starting_position": "출전 포지션",
            "appearance_type": "출전 구분",
        }
    )
    st.dataframe(
        display_games.drop(columns=["match_id"]),
        hide_index=True,
        use_container_width=True,
        column_config={"경기일": st.column_config.DateColumn(format="YYYY-MM-DD")},
    )

    game_labels = {
        int(row.match_id): (
            f"{row.match_date:%Y-%m-%d} | "
            f"{row.away_team} {row.away_final_score} : "
            f"{row.home_final_score} {row.home_team}"
        )
        for row in games.itertuples()
    }
    selected_match_id = st.selectbox(
        "이닝별 점수를 볼 경기",
        options=list(game_labels),
        format_func=game_labels.get,
    )
    scores = get_inning_scores(engine, selected_match_id)
    if scores.empty:
        st.caption("선택한 경기의 이닝별 점수가 없습니다.")
        return

    score_table = scores.set_index("inning").T
    score_table.index = ["원정팀", "홈팀"]
    score_table.columns = [f"{inning}회" for inning in score_table.columns]
    st.dataframe(score_table, use_container_width=True)


st.title("야구 데이터 통계")
st.caption("구단을 선택하고 선수의 출전 경기와 이닝별 점수를 확인하세요.")

host, port, user, password, database, submitted = connection_form()

if submitted:
    st.session_state["db_config"] = {
        "host": host,
        "port": port,
        "user": user,
        "password": password,
        "database": database,
    }

if "db_config" not in st.session_state:
    st.info("왼쪽에서 MariaDB 정보를 입력한 뒤 연결하기를 누르세요.")
    st.stop()

config = st.session_state["db_config"]

try:
    engine = get_engine(**config)
    test_connection(engine)
    teams = get_teams(engine)
except Exception as exc:
    st.error("MariaDB에 연결하지 못했습니다. 서버 실행 여부와 계정 정보를 확인하세요.")
    with st.expander("오류 내용"):
        st.code(str(exc))
    st.stop()

with st.sidebar:
    st.success(f"{config['database']} 연결됨")

if teams.empty:
    st.warning("teams 테이블에 구단 데이터가 없습니다.")
    st.stop()

selected_team_id = st.selectbox(
    "구단 선택",
    options=teams["team_id"].astype(int).tolist(),
    format_func=lambda team_id: teams.loc[
        teams["team_id"] == team_id, "team_name"
    ].iloc[0],
)
selected_team = teams.loc[teams["team_id"] == selected_team_id].iloc[0]
players = get_players(engine, selected_team_id)

st.subheader(f"{selected_team['team_name']} 선수단")
st.caption(f"{int(selected_team['founded_year'])}년 창단 · 선수 {len(players)}명")

if players.empty:
    st.warning("선택한 구단에 등록된 선수가 없습니다.")
    st.stop()

player_table = players.rename(
    columns={
        "player_name": "선수명",
        "back_number": "등번호",
        "birth_year": "출생 연도",
        "position": "포지션",
    }
)
st.dataframe(
    player_table.drop(columns=["player_id"]),
    hide_index=True,
    use_container_width=True,
)

selected_player_id = st.selectbox(
    "선수 선택",
    options=players["player_id"].astype(int).tolist(),
    format_func=lambda player_id: players.loc[
        players["player_id"] == player_id, "player_name"
    ].iloc[0],
)
selected_player = players.loc[players["player_id"] == selected_player_id].iloc[0]
display_player_games(engine, selected_player)

