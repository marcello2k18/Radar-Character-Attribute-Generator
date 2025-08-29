# Create a Streamlit app file for a customizable radar chart builder
from pathlib import Path

app_code = r'''
import math
from io import BytesIO
from typing import List, Dict

import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

st.set_page_config(page_title="Radar Chart Builder", page_icon="📈", layout="wide")

# ---------- Session State Init ----------
if "attrs" not in st.session_state:
    st.session_state.attrs: List[Dict[str, float]] = [
        {"name": "Speed", "value": 70.0},
        {"name": "Durability", "value": 40.0},
        {"name": "Intelligence", "value": 60.0},
        {"name": "Agility", "value": 80.0},
        {"name": "Strength", "value": 55.0},
    ]

if "series_name" not in st.session_state:
    st.session_state.series_name = "Shadow Descendant"

# ---------- Sidebar Controls ----------
st.sidebar.header("Global Settings")
st.sidebar.caption("Atur skala dan ukuran gambar.")
max_value = st.sidebar.number_input("Max (skala)", min_value=10, value=100, step=5)
size_px = st.sidebar.slider("Image size (px)", min_value=400, max_value=2000, value=900, step=50)
fill_alpha = st.sidebar.slider("Fill opacity", 0.0, 1.0, 0.25, 0.05)
show_grid = st.sidebar.checkbox("Show grid", value=True)
show_values = st.sidebar.checkbox("Label values", value=True)

col_left, col_right = st.columns([0.55, 0.45])

# ---------- Left: Attribute Manager ----------
with col_left:
    st.title("Radar Chart Builder")

    st.text_input("Series/Character Name", key="series_name")
    st.subheader("Attributes")
    st.caption("Tambah item, ubah value, dan hapus sesuai kebutuhan.")

    add_cols = st.columns([0.6, 0.25, 0.15])
    with add_cols[0]:
        new_name = st.text_input("Add attribute name", value="", placeholder="e.g., Speed")
    with add_cols[1]:
        new_value = st.number_input("Value", min_value=0.0, value=50.0, step=1.0, key="new_value")
    with add_cols[2]:
        if st.button("Add", use_container_width=True, type="primary"):
            name = (new_name or f"item {len(st.session_state.attrs)+1}").strip()
            if any(a["name"].lower() == name.lower() for a in st.session_state.attrs):
                st.warning("Attribute name already exists. Please use a unique name.")
            else:
                st.session_state.attrs.append({"name": name, "value": float(new_value)})

    # Render editable rows
    for idx, attr in enumerate(list(st.session_state.attrs)):
        row = st.columns([0.5, 0.3, 0.2])
        with row[0]:
            st.session_state.attrs[idx]["name"] = st.text_input(
                "Name", value=attr["name"], key=f"name_{idx}"
            )
        with row[1]:
            st.session_state.attrs[idx]["value"] = st.number_input(
                "Value",
                min_value=0.0,
                value=float(attr["value"]),
                step=1.0,
                key=f"value_{idx}",
            )
        with row[2]:
            if st.button("Delete", key=f"delete_{idx}"):
                st.session_state.attrs.pop(idx)
                st.rerun()

    c1, c2 = st.columns(2)
    with c1:
        if st.button("Reset to Example"):
            st.session_state.attrs = [
                {"name": "Speed", "value": 70.0},
                {"name": "Durability", "value": 40.0},
                {"name": "Intelligence", "value": 60.0},
                {"name": "Agility", "value": 80.0},
                {"name": "Strength", "value": 55.0},
            ]
            st.session_state.series_name = "Shadow Descendant"
            st.rerun()
    with c2:
        if st.button("Clear All"):
            st.session_state.attrs = []

# ---------- Right: Radar Preview & Export ----------
def make_radar(names: List[str], values: List[float], max_v: float, size: int, label: str):
    # Angles for axes
    N = len(names)
    if N < 3:
        raise ValueError("Minimal 3 attributes diperlukan untuk membuat radar chart.")
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    values = values[:]  # copy
    # close the loop
    angles += angles[:1]
    values += values[:1]

    # Figure
    fig = plt.figure(figsize=(size/100, size/100), dpi=100)  # size in inches * dpi = px
    ax = plt.subplot(111, polar=True)

    if show_grid:
        ax.set_rgrids(np.linspace(0, max_v, 6))
    else:
        ax.grid(False)

    # Draw outline and fill (use default colors)
    ax.plot(angles, values, linewidth=2, linestyle="-", label=label)
    ax.fill(angles, values, alpha=fill_alpha)

    # Set the labels
    ax.set_thetagrids(np.degrees(angles[:-1]), names)
    ax.set_ylim(0, max_v)
    ax.set_title(label)

    if show_values:
        for angle, v, n in zip(angles[:-1], values[:-1], names):
            ax.text(angle, v + max_v*0.03, f"{int(v)}", ha="center", va="center")

    ax.legend(loc="upper right", bbox_to_anchor=(1.2, 1.15))
    fig.tight_layout()
    return fig

with col_right:
    st.subheader("Preview")
    names = [a["name"] for a in st.session_state.attrs]
    vals = [min(max_value, max(0.0, float(a["value"]))) for a in st.session_state.attrs]

    error = None
    fig = None
    if len(names) >= 3:
        try:
            fig = make_radar(names, vals, max_value, size_px, st.session_state.series_name or "Series")
            st.pyplot(fig, use_container_width=True)
        except Exception as e:
            error = str(e)
            st.error(error)
    else:
        st.info("Tambahkan minimal 3 attributes untuk melihat preview.")

    st.divider()
    st.subheader("Export Image")

    if fig is not None:
        buf = BytesIO()
        fig.savefig(buf, format="png", dpi=100, bbox_inches="tight")
        st.download_button(
            "Download PNG",
            data=buf.getvalue(),
            file_name=f"{(st.session_state.series_name or 'radar').replace(' ', '_')}.png",
            mime="image/png",
            use_container_width=True,
        )
    else:
        st.button("Download PNG", disabled=True, use_container_width=True)

st.caption("Tip: Kamu bisa atur skala 'Max' (mis. 10, 100, 1000) sesuai kebutuhan penilaian.")
'''

reqs = "streamlit\nmatplotlib\nnumpy\n"

base = Path("/mnt/data")
(base / "radar_streamlit_app.py").write_text(app_code, encoding="utf-8")
(base / "requirements.txt").write_text(reqs, encoding="utf-8")

print("Files written:", [str(base / "radar_streamlit_app.py"), str(base / "requirements.txt")])
