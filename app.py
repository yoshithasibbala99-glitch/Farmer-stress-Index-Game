import streamlit as st
import pandas as pd
import geopandas as gpd
from sklearn.preprocessing import MinMaxScaler
import matplotlib.pyplot as plt

st.title("🌾 Farmer Stress Map (AP & Karnataka)")

# ======================
# LOAD DATA
# ======================
df = pd.read_excel("agri_dataset_500_samples.xlsx")

# Aggregate district level
df = df.groupby("Region").mean(numeric_only=True).reset_index()

# ======================
# LOAD SHAPEFILE
# ======================
gdf = gpd.read_file("ap_kar_shapefile.shp")

# Rename column
gdf = gdf.rename(columns={"shapeName": "Region"})

# ======================
# FIX REGION NAMES (IMPORTANT 🔥)
# ======================

# Dataset cleanup
df["Region"] = df["Region"].str.upper().str.strip()

# Shapefile cleanup
gdf["Region"] = gdf["Region"].str.upper().str.strip()

# Remove "DISTRICT" word if present
gdf["Region"] = gdf["Region"].str.replace(" DISTRICT", "", regex=False)

# ======================
# MERGE
# ======================
geo_df = gdf.merge(df, on="Region")

st.write("Merged rows:", len(geo_df))

# ======================
# IF MERGE FAILS → DEBUG
# ======================
if geo_df.empty:
    st.error("❌ Merge failed. Region names do not match.")

    st.write("Shapefile Regions:", gdf["Region"].unique())
    st.write("Dataset Regions:", df["Region"].unique())

# ======================
# CONTINUE IF SUCCESS
# ======================
else:

    cols = ["Rainfall","Price","Cost","Yield","Irrigation"]

    scaler = MinMaxScaler()
    geo_df[cols] = scaler.fit_transform(geo_df[cols])

    # ======================
    # FSI CALCULATION
    # ======================
    geo_df["FSI"] = (
        (1 - geo_df["Rainfall"]) +
        (1 - geo_df["Yield"]) +
        (1 - geo_df["Price"]) +
        geo_df["Cost"] -
        geo_df["Irrigation"]
    ) / 5

    # ======================
    # CLASSIFY
    # ======================
    geo_df["Stress"] = pd.qcut(
        geo_df["FSI"], 3, labels=["Low","Medium","High"]
    )

    # ======================
    # MAP
    # ======================
    geo_df["geometry"] = geo_df["geometry"].simplify(0.05)

    fig, ax = plt.subplots()
    geo_df.plot(column="Stress", cmap="RdYlGn_r", legend=True, ax=ax)

    plt.title("Farmer Stress Map")
    st.pyplot(fig)
