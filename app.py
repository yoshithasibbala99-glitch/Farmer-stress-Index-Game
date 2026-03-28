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

df = df.groupby("Region").mean(numeric_only=True).reset_index()
df["Region"] = df["Region"].str.upper().str.strip()

# ======================
# LOAD SHAPEFILE
# ======================
gdf = gpd.read_file("ap_kar_shapefile.shp")

gdf = gdf.rename(columns={"shapeName": "Region"})
gdf["Region"] = gdf["Region"].str.upper().str.strip()

# ======================
# MERGE
# ======================
geo_df = gdf.merge(df, on="Region")

st.write("Merged rows:", len(geo_df))

# ======================
# PROCESS ONLY IF DATA EXISTS
# ======================
if not geo_df.empty:

    cols = ["Rainfall","Price","Cost","Yield","Irrigation"]

    scaler = MinMaxScaler()
    geo_df[cols] = scaler.fit_transform(geo_df[cols])

    # FSI
    geo_df["FSI"] = (
        (1 - geo_df["Rainfall"]) +
        (1 - geo_df["Yield"]) +
        (1 - geo_df["Price"]) +
        geo_df["Cost"] -
        geo_df["Irrigation"]
    ) / 5

    # Classification
    geo_df["Stress"] = pd.qcut(
        geo_df["FSI"], 3, labels=["Low","Medium","High"]
    )

    # Map
    geo_df["geometry"] = geo_df["geometry"].simplify(0.05)

    fig, ax = plt.subplots()
    geo_df.plot(column="Stress", cmap="RdYlGn_r", legend=True, ax=ax)

    plt.title("Farmer Stress Map")
    st.pyplot(fig)

else:
    st.error("❌ Merge failed. Region names do not match.")