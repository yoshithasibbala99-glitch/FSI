import streamlit as st
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from sklearn.preprocessing import MinMaxScaler

# =========================
# PAGE SETTINGS
# =========================
st.set_page_config(page_title="Farmer Stress Game", layout="wide")

st.title("🌾 Farmer Stress Index Game")
st.markdown("Analyze farmer stress across districts of Andhra Pradesh & Karnataka")

# =========================
# LOAD DATA
# =========================
df = pd.read_excel("agri_dataset_500_samples.xlsx")

# Clean dataset
df["Region"] = df["Region"].str.upper().str.strip()

# Aggregate district level
df = df.groupby("Region").mean(numeric_only=True).reset_index()

# =========================
# # ======================
# LOAD SHAPEFILE
# ======================
gdf = gpd.read_file("ap_kar_shapefile.shp")

st.write("🔍 Shapefile Columns:", gdf.columns)

# Try all possible names
possible_cols = ["NAME_2", "DISTRICT", "shapeName", "ADM2_NAME", "NAME"]

found = None
for col in possible_cols:
    if col in gdf.columns:
        found = col
        break

if found:
    st.success(f"✅ Using column: {found}")
    gdf = gdf.rename(columns={found: "Region"})
else:
    st.error("❌ No valid district column found")
    st.stop()

gdf["Region"] = gdf["Region"].str.upper().str.strip()
# =========================
# MERGE DATA
# =========================
geo_df = gdf.merge(df, on="Region")

st.subheader("📊 Merge Status")
st.write(f"✅ Merged rows: {len(geo_df)}")

if geo_df.empty:
    st.error("❌ Merge failed. Region names do not match.")
    st.stop()

# =========================
# NORMALIZATION
# =========================
cols = ["Rainfall", "Price", "Cost", "Yield", "Irrigation"]

scaler = MinMaxScaler()
geo_df[cols] = scaler.fit_transform(geo_df[cols])

# =========================
# FSI CALCULATION
# =========================
geo_df["FSI"] = (
    (1 - geo_df["Rainfall"]) +
    (1 - geo_df["Yield"]) +
    (1 - geo_df["Price"]) +
    geo_df["Cost"] -
    geo_df["Irrigation"]
) / 5

# =========================
# CLASSIFY STRESS
# =========================
geo_df["Stress"] = pd.qcut(
    geo_df["FSI"], 3,
    labels=["Low 😊", "Medium 😐", "High 😟"]
)

# =========================
# GAME SECTION 🎮
# =========================
st.subheader("🎮 Farmer Stress Game")

selected_region = st.selectbox("Select District", geo_df["Region"])

region_data = geo_df[geo_df["Region"] == selected_region]

if not region_data.empty:
    stress = region_data["Stress"].values[0]
    fsi = region_data["FSI"].values[0]

    st.write(f"### 📍 District: {selected_region}")
    st.write(f"### ⚠ Stress Level: {stress}")
    st.write(f"### 📊 FSI Score: {round(fsi, 2)}")

    if "High" in stress:
        st.error("🚨 High Stress! Immediate intervention needed")
    elif "Medium" in stress:
        st.warning("⚠ Moderate Stress. Monitor closely")
    else:
        st.success("✅ Low Stress. Farmers are doing well")

# =========================
# MAP VISUALIZATION
# =========================
st.subheader("🗺 Stress Map")

geo_df["geometry"] = geo_df["geometry"].simplify(0.05)

fig, ax = plt.subplots(1, 1, figsize=(10, 6))

geo_df.plot(
    column="Stress",
    cmap="RdYlGn_r",
    legend=True,
    ax=ax
)

ax.set_title("Farmer Stress Map (AP & Karnataka)")
ax.axis("off")

st.pyplot(fig)
