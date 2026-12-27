from __future__ import annotations

from pathlib import Path

import streamlit as st

HERE = Path(__file__).resolve().parent

st.navigation(
    [
        st.Page(HERE / "ugb_s3_viewer.py", title="UGB", icon="🧪", url_path="ugb", default=True),
        st.Page(HERE / "cvtg_s3_viewer.py", title="CVTG", icon="🔤", url_path="cvtg"),
        st.Page(HERE / "qimagebench_s3_viewer.py", title="QImageBench", icon="🖼️", url_path="qimagebench"),
        st.Page(HERE / "experiment_arm_viewer.py", title="Experiment Arms", icon="🧬", url_path="experiment_arm"),
        st.Page(HERE / "experiment_arm_cfg1_viewer.py", title="Experiment Arms cfg1", icon="🧬", url_path="experiment_arm_cfg1"),
        st.Page(HERE / "experiment_arm_cfg4_viewer.py", title="Experiment Arms cfg4", icon="🧬", url_path="experiment_arm_cfg4"),
        st.Page(HERE / "experiment_arm_cfg3_viewer.py", title="Experiment Arms cfg3", icon="🧬", url_path="experiment_arm_cfg3"),
        st.Page(HERE / "experiment_arm_cfg2_viewer.py", title="Experiment Arms cfg2", icon="🧬", url_path="experiment_arm_cfg2"),
        st.Page(HERE / "experiment_arm_cfg1p5_viewer.py", title="Experiment Arms cfg1.5", icon="🧬", url_path="experiment_arm_cfg1p5"),
        st.Page(HERE / "lance_image_db_viewer.py", title="Midtrain", icon="🗂️", url_path="midtrain"),
        st.Page(HERE / "qjudge_viewer.py", title="QJudge", icon="⚖️", url_path="qjudge"),
        st.Page(HERE / "edit_source_viewer.py", title="Edit Source", icon="✂️", url_path="edit_source"),
        st.Page(HERE / "lance_image_offdb_viewer.py", title="Midtrain OffDB", icon="🗃️", url_path="midtrain_offdb"),
    ],
    position="hidden",
).run()
