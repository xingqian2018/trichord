from __future__ import annotations

from pathlib import Path

import streamlit as st

HERE = Path(__file__).resolve().parent

st.navigation(
    [
        st.Page(HERE / "ugb_s3_viewer.py", title="UGB", icon="🧪", url_path="ugb", default=True),
        st.Page(HERE / "cvtg_s3_viewer.py", title="CVTG", icon="🔤", url_path="cvtg"),
        st.Page(HERE / "qimagebench_s3_viewer.py", title="QImageBench", icon="🖼️", url_path="qimagebench"),
        st.Page(HERE / "lance_image_db_viewer.py", title="Midtrain", icon="🗂️", url_path="midtrain"),
        st.Page(HERE / "qjudge_viewer.py", title="QJudge", icon="⚖️", url_path="qjudge"),
    ],
    position="hidden",
).run()
