import json
import pandas as pd
import geopandas as gpd
import folium
import branca.colormap as cm

CSV_PATH = "gyeonggi_governor_emd_results.csv"
GEOJSON_PATH = "gyeonggi_emd.geojson"
OUT_PATH = "gyeonggi_governor_map_final.html"
UNMATCHED_GEO_PATH = "unmatched_geo.csv"
UNMATCHED_CSV_PATH = "unmatched_csv.csv"

df = pd.read_csv(CSV_PATH)
gdf = gpd.read_file(GEOJSON_PATH)

# 전국 행정동 경계파일이면 경기도만 사용
if "sidonm" in gdf.columns:
    gdf = gdf[gdf["sidonm"].astype(str) == "경기도"].copy()
elif "adm_nm" in gdf.columns:
    gdf = gdf[gdf["adm_nm"].astype(str).str.startswith("경기도 ")].copy()

print(gdf.columns)
print(gdf.head())

# 경계파일의 행정동명 컬럼 자동 추정
name_col = None
for c in gdf.columns:
    if c in ["adm_nm", "ADM_NM", "adm_nm_kr", "행정동명", "emd_nm", "EMD_NM", "읍면동명"]:
        name_col = c
        break

if name_col is None:
    raise ValueError("행정동명 컬럼을 못 찾음. 위에 출력된 gdf.columns를 나한테 보여줘.")

gdf["지도_읍면동명"] = gdf[name_col].astype(str).str.split().str[-1]
gdf["시군구읍면동"] = gdf[name_col].astype(str)

# 선관위 CSV: 수원시장안구 + 파장동
# GeoJSON: 경기도 수원시 장안구 파장동
# 띄어쓰기와 '경기도'를 제거해서 매칭
df["merge_key"] = (df["시군구"].astype(str) + df["읍면동명"].astype(str)).str.replace(" ", "", regex=False)
gdf["merge_key"] = (
    gdf["시군구읍면동"]
    .astype(str)
    .str.replace("경기도", "", regex=False)
    .str.replace(" ", "", regex=False)
)

# 선관위 선거구/구청 명칭과 최신 행정동 경계 명칭이 다른 15개 보정
alias_map = {
    "수원시장안구율천동": "수원시권선구율천동",
    "수원시권선구세류1동": "수원시팔달구세류1동",
    "부천시원미구역곡1동": "부천시소사구역곡1동",
    "부천시원미구역곡2동": "부천시소사구역곡2동",
    "부천시원미구소사동": "부천시소사구소사동",
    "고양시일산동구식사동": "고양시덕양구식사동",
    "고양시일산서구일산2동": "고양시일산동구일산2동",
    "화성시효행구정남면": "화성시만세구정남면",
    "화성시효행구매송면": "화성시만세구매송면",
    "화성시효행구비봉면": "화성시만세구비봉면",
    "화성시동탄구동탄3동": "화성시병점구동탄3동",
    "용인시수지구죽전1동": "용인시기흥구죽전1동",
    "용인시수지구죽전2동": "용인시기흥구죽전2동",
    "용인시수지구죽전3동": "용인시기흥구죽전3동",
    "용인시수지구상현2동": "용인시기흥구상현2동",
}

gdf["merge_key"] = gdf["merge_key"].replace(alias_map)

merged = gdf.merge(df, on="merge_key", how="left", suffixes=("_geo", ""))

# tooltip에서 쓸 명확한 컬럼 생성
merged["읍면동"] = merged["읍면동명"].fillna(merged["지도_읍면동명"])
for col in ["격차", "추미애득표율", "양향자득표율"]:
    merged[col] = merged[col].round(1)

unmatched_geo = merged[merged["격차"].isna()][[name_col, "merge_key"]].copy()
unmatched_geo.to_csv(UNMATCHED_GEO_PATH, index=False, encoding="utf-8-sig")

matched_keys = set(merged[merged["격차"].notna()]["merge_key"].dropna().astype(str))
unmatched_csv = df[~df["merge_key"].astype(str).isin(matched_keys)].copy()
unmatched_csv[["시군구", "읍면동명", "merge_key", "추미애", "양향자", "격차"]].to_csv(
    UNMATCHED_CSV_PATH,
    index=False,
    encoding="utf-8-sig",
)
print("지도 경계:", len(gdf))
print("매칭 성공:", merged["격차"].notna().sum())
print("매칭 실패 예시:")
print(merged[merged["격차"].isna()][[name_col, "merge_key"]].head(20))

m = folium.Map(location=[37.45, 127.2], zoom_start=8, tiles="cartodbpositron")

colormap = cm.LinearColormap(
    colors=["red", "white", "blue"],
    vmin=-40,
    vmax=40,
    caption="추미애 - 양향자 격차(%p)"
)

def style_function(feature):
    gap = feature["properties"].get("격차")
    if gap is None:
        return {"fillColor": "#cccccc", "color": "#555555", "weight": 0.4, "fillOpacity": 0.4}
    return {
        "fillColor": colormap(gap),
        "color": "#555555",
        "weight": 0.4,
        "fillOpacity": 0.75,
    }

folium.GeoJson(
    merged,
    style_function=style_function,
    tooltip=folium.GeoJsonTooltip(
        fields=["시군구", "읍면동", "승자", "격차", "추미애득표율", "양향자득표율"],
        aliases=["시군구", "읍면동", "승자", "격차(%p)", "추미애(%)", "양향자(%)"],
        localize=True,
    ),
).add_to(m)

colormap.add_to(m)
m.save(OUT_PATH)

print("완료:", OUT_PATH)