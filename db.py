from urllib.parse import quote_plus

import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine


@st.cache_resource
def get_engine(
    host: str,
    port: int,
    user: str,
    password: str,
    database: str,
) -> Engine:
    encoded_user = quote_plus(user)
    encoded_password = quote_plus(password)
    url = (
        f"mysql+pymysql://{encoded_user}:{encoded_password}"
        f"@{host}:{port}/{database}?charset=utf8mb4"
    )
    return create_engine(
        url,
        pool_pre_ping=True,
        pool_recycle=1800,
        connect_args={"connect_timeout": 5},
    )


def test_connection(engine: Engine) -> None:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

