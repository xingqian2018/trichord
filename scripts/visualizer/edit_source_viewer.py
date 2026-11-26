from __future__ import annotations

import io
import json
import os
import random
import tempfile
from pathlib import Path

import boto3
import lance
import streamlit as st
import yaml
from PIL import Image

GCS_CONFIG_PATH = os.path.expanduser("~/.config/dir/config.yaml")
GCS_CONFIG_PROFILE = "team-gcs-cosmos"
IMAGE_CRED_PATH = os.path.expanduser("~/Project/imaginaire4_sila/credentials/gcs.secret")
FRAGMENT_MAP_PATH = Path(__file__).resolve().parent / "edit_source_fragment_map.json"
STORAGE_OPTIONS = {"client_max_retries": "15", "client_retry_timeout": "300", "request_timeout": "3m", "connect_timeout": "30s"}
PBSS_TO_GCS = {
    "logged_images": ("nv-00-10206-images", "logged_images"),
    "annotated_data": ("nv-00-10206-images", "annotated_data"),
    "webdataset": ("nv-00-10206-webdataset-images", ""),
    "debug": ("nv-00-10206-images", "debug"),
}
GCS_NATIVE_BUCKETS = {"nv-00-10206-images", "nv-00-10206-webdataset-images"}
IN_MAIN_TABLE = {"coyo_700m", "datacomp_1b"}
GRID_COLUMNS = 4
GRID_MAX_SIDE = 480
META_COLUMNS = ["source_dataset", "source_image_uri", "source_uuid", "edit_pair_dataset_name", "edit_type", "edit_instr_v0_edit_instruction"]

st.set_page_config(page_title="Edit Source Image Viewer", page_icon="🖼️", layout="wide")


@st.cache_resource
def setup_google_auth() -> None:
    with open(GCS_CONFIG_PATH) as f:
        cfg = yaml.safe_load(f)
    key = json.loads(cfg["gcp"]["service_account_profiles"][GCS_CONFIG_PROFILE]["json_string"])
    tf = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
    json.dump(key, tf)
    tf.close()
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = tf.name


@st.cache_resource
def make_s3_client():
    with open(IMAGE_CRED_PATH) as f:
        cred = json.load(f)
    return boto3.client(
        "s3",
        aws_access_key_id=cred["aws_access_key_id"],
        aws_secret_access_key=cred["aws_secret_access_key"],
        endpoint_url=cred["endpoint_url"],
        region_name=cred.get("region_name", ""),
    )


@st.cache_data
def load_fragment_map() -> dict:
    return json.loads(FRAGMENT_MAP_PATH.read_text())


@st.cache_resource(show_spinner="Opening table...")
def open_dataset(table_uri: str) -> "lance.LanceDataset":
    return lance.dataset(table_uri, storage_options=STORAGE_OPTIONS)


def resolve_bucket(bucket: str, object_path: str) -> tuple[str, str]:
    if bucket in GCS_NATIVE_BUCKETS:
        return bucket, object_path
    if bucket in PBSS_TO_GCS:
        gcs_bucket, prefix = PBSS_TO_GCS[bucket]
        return gcs_bucket, f"{prefix}/{object_path}" if prefix else object_path
    raise ValueError(f"Unknown bucket: {bucket}")


@st.cache_data(show_spinner=False, max_entries=512)
def download_image_bytes(uri: str) -> bytes:
    if uri.startswith("gs://"):
        bucket, key = uri[len("gs://"):].split("/", 1)
        return make_s3_client().get_object(Bucket=bucket, Key=key)["Body"].read()
    rest = uri[len("s3r:"):].split("//", 1)[1].rsplit("@", 1)[0]
    bucket_and_path, range_part = rest.rsplit(":", 1)
    bucket, object_path = bucket_and_path.split("/", 1)
    start, length = map(int, range_part.split("-"))
    gcs_bucket, gcs_key = resolve_bucket(bucket, object_path)
    return make_s3_client().get_object(Bucket=gcs_bucket, Key=gcs_key, Range=f"bytes={start}-{start + length - 1}")["Body"].read()


@st.cache_data(show_spinner=False, max_entries=1024)
def preview_bytes(uri: str, max_side: int) -> bytes:
    image = Image.open(io.BytesIO(download_image_bytes(uri)))
    image.draft("RGB", (max_side, max_side))
    image = image.convert("RGB")
    image.thumbnail((max_side, max_side))
    out = io.BytesIO()
    image.save(out, format="JPEG", quality=90)
    return out.getvalue()


@st.cache_data(show_spinner="Loading rows...")
def load_rows(table_uri: str, fragment_id: int, source_dataset: str, row_limit: int, seed: int) -> list[dict]:
    dataset = open_dataset(table_uri)
    fragment = dataset.get_fragment(fragment_id)
    table = fragment.to_table(columns=META_COLUMNS, filter=f"source_dataset = '{source_dataset}' AND source_image_uri IS NOT NULL")
    rows = table.to_pylist()
    seen = set()
    unique = []
    for row in rows:
        if row["source_uuid"] in seen:
            continue
        seen.add(row["source_uuid"])
        unique.append(row)
    random.Random(seed).shuffle(unique)
    return unique[:row_limit]


def show_image(row: dict, max_side: int) -> None:
    try:
        st.image(preview_bytes(row["source_image_uri"], max_side), width="stretch")
    except Exception as e:
        st.error(f"Failed to load image: {e}")


def render_grid(rows: list[dict]) -> None:
    for start in range(0, len(rows), GRID_COLUMNS):
        cols = st.columns(GRID_COLUMNS)
        for col, row in zip(cols, rows[start : start + GRID_COLUMNS]):
            with col:
                show_image(row, GRID_MAX_SIDE)
                st.caption(row["source_uuid"])


def render_detail(rows: list[dict], key: str) -> None:
    if key not in st.session_state:
        st.session_state[key] = 0
    st.session_state[key] = min(st.session_state[key], len(rows) - 1)
    col_prev, col_next, col_jump = st.columns([1, 1, 3])
    with col_prev:
        if st.button("⬅️ Previous", disabled=st.session_state[key] == 0):
            st.session_state[key] -= 1
    with col_next:
        if st.button("Next ➡️", disabled=st.session_state[key] == len(rows) - 1):
            st.session_state[key] += 1
    with col_jump:
        st.session_state[key] = st.slider("Row", 0, len(rows) - 1, st.session_state[key])
    row = rows[st.session_state[key]]
    image_col, meta_col = st.columns([3, 2])
    with image_col:
        try:
            st.image(download_image_bytes(row["source_image_uri"]), width="stretch")
        except Exception as e:
            st.error(f"Failed to load image: {e}")
    with meta_col:
        st.json({k: v for k, v in row.items() if v is not None}, expanded=True)


def main() -> None:
    st.title("🖼️ Edit Source Image Viewer")
    st.caption("Original (unedited) source images from image_edit_pairs, excluding sources already in image_meta_table_full (coyo_700m, datacomp_1b)")
    setup_google_auth()
    fmap = load_fragment_map()
    table_uri = fmap["main_table"]
    datasets = fmap["datasets"]

    with st.sidebar:
        st.header("Dataset")
        names = sorted((n for n in datasets if n not in IN_MAIN_TABLE), key=lambda n: -datasets[n]["rows"])
        source_dataset = st.selectbox(
            "source_dataset",
            names,
            format_func=lambda n: f"{n} ({datasets[n]['rows']:,} rows, {len(datasets[n]['fragments'])} frags)",
        )
        frag_counts = datasets[source_dataset]["fragments"]
        frag_ids = [int(f) for f in frag_counts]
        st.caption(f"{table_uri}\nfragment map at table version {fmap['table_version']}")

        st.header("Segment")
        frag_key = f"frag_idx::{source_dataset}"
        if frag_key not in st.session_state:
            st.session_state[frag_key] = 0
        if st.button("🎲 Random fragment", disabled=len(frag_ids) == 1):
            st.session_state[frag_key] = random.randrange(len(frag_ids))
        st.session_state[frag_key] = st.number_input(
            f"Fragment index (0-{len(frag_ids) - 1})",
            min_value=0,
            max_value=len(frag_ids) - 1,
            value=min(st.session_state[frag_key], len(frag_ids) - 1),
        )
        fragment_id = frag_ids[st.session_state[frag_key]]
        st.caption(f"fragment_id = {fragment_id} · {frag_counts[str(fragment_id)]:,} rows")

        st.header("Sampling")
        row_limit = st.slider("Images to sample", min_value=4, max_value=96, value=16, step=4)
        if "sample_seed" not in st.session_state:
            st.session_state["sample_seed"] = 0
        if st.button("🔀 Resample"):
            st.session_state["sample_seed"] += 1
        view = st.radio("View", ["Grid", "Detail"], horizontal=True)

    rows = load_rows(table_uri, fragment_id, source_dataset, row_limit, st.session_state["sample_seed"])
    if not rows:
        st.warning(f"No {source_dataset} rows in fragment {fragment_id}.")
        return
    st.subheader(f"{source_dataset} · fragment {fragment_id} · {len(rows)} unique source image(s)")
    if view == "Grid":
        render_grid(rows)
    else:
        render_detail(rows, f"row_idx::{source_dataset}::{fragment_id}::{st.session_state['sample_seed']}")


if __name__ == "__main__":
    main()
