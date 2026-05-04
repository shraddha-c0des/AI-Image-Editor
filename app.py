from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from pydantic import ValidationError

load_dotenv(Path(__file__).parent / ".env", override=False)

from relight.containers import build_container  # noqa: E402
from relight.ui.pages import render  # noqa: E402
from relight.ui.setup_help import render_setup_help  # noqa: E402


@st.cache_resource
def _container():
    return build_container()


try:
    render(_container())
except ValidationError as exc:
    render_setup_help(exc)
