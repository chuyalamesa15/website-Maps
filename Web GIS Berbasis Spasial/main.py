"""
WebGIS Backend API - FastAPI
Data: Tematik BJB - Banjarmasin / Kalimantan Selatan
"""

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
import pandas as pd
import json
import math
import os
import httpx
from typing import Optional, List

app = FastAPI(
    title="WebGIS Tematik BJB API",
    description="Spatial Data API untuk Peta Tematik Banjarmasin",
    version="1.0.0"
)

# CORS untuk React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Load data ──────────────────────────────────────────────────────────────────
DATA_PATH = os.path.join(os.path.dirname(__file__), "../data/tematikbjb_webgis.csv")
KMZ_PATH  = os.path.join(os.path.dirname(__file__), "../data/tematik_tugaswebgis.kmz")
KML_PATH  = os.path.join(os.path.dirname(__file__), "../data/doc.kml")

df = pd.read_csv(DATA_PATH)
df["nama"] = df["nama"].fillna("(Tidak Ada Nama)")

# Category icon & color map
CATEGORY_META = {
    "muslim":               {"icon": "mosque",         "color": "#1a7a4a", "label": "Masjid / Musholla"},
    "christian":            {"icon": "church",          "color": "#8B4513", "label": "Gereja"},
    "christian_protestant": {"icon": "church",          "color": "#6B3A9E", "label": "Gereja Protestan"},
    "christian_evangelical":{"icon": "church",          "color": "#9B59B6", "label": "Gereja Evangelis"},
    "school":               {"icon": "school",          "color": "#2980B9", "label": "Sekolah"},
    "university":           {"icon": "university",      "color": "#1A5276", "label": "Universitas"},
    "kindergarten":         {"icon": "child",           "color": "#76D7C4", "label": "TK / PAUD"},
    "hospital":             {"icon": "hospital",        "color": "#E74C3C", "label": "Rumah Sakit"},
    "clinic":               {"icon": "medical-cross",   "color": "#EC407A", "label": "Klinik"},
    "pharmacy":             {"icon": "pills",           "color": "#E91E63", "label": "Apotek"},
    "doctors":              {"icon": "user-md",         "color": "#C0392B", "label": "Dokter"},
    "bank":                 {"icon": "bank",            "color": "#F39C12", "label": "Bank"},
    "atm":                  {"icon": "credit-card",     "color": "#F1C40F", "label": "ATM"},
    "restaurant":           {"icon": "utensils",        "color": "#E67E22", "label": "Restoran"},
    "cafe":                 {"icon": "coffee",          "color": "#A0522D", "label": "Kafe"},
    "fast_food":            {"icon": "hamburger",       "color": "#FF6B35", "label": "Fast Food"},
    "bakery":               {"icon": "bread-slice",     "color": "#D4AC0D", "label": "Bakeri"},
    "food_court":           {"icon": "store",           "color": "#CA6F1E", "label": "Food Court"},
    "hotel":                {"icon": "hotel",           "color": "#8E44AD", "label": "Hotel"},
    "hostel":               {"icon": "bed",             "color": "#9B59B6", "label": "Hostel"},
    "guesthouse":           {"icon": "home",            "color": "#BB8FCE", "label": "Penginapan"},
    "motel":                {"icon": "car",             "color": "#7D3C98", "label": "Motel"},
    "convenience":          {"icon": "shopping-bag",    "color": "#27AE60", "label": "Toko Kelontong"},
    "supermarket":          {"icon": "cart-shopping",   "color": "#229954", "label": "Supermarket"},
    "mall":                 {"icon": "building",        "color": "#2ECC71", "label": "Mall"},
    "marketplace":          {"icon": "store",           "color": "#1E8449", "label": "Pasar"},
    "kiosk":                {"icon": "kiosk",           "color": "#58D68D", "label": "Kios"},
    "park":                 {"icon": "tree",            "color": "#117A65", "label": "Taman"},
    "pitch":                {"icon": "futbol",          "color": "#148F77", "label": "Lapangan"},
    "sports_centre":        {"icon": "dumbbell",        "color": "#0E6655", "label": "Pusat Olahraga"},
    "stadium":              {"icon": "flag",            "color": "#0B5345", "label": "Stadion"},
    "swimming_pool":        {"icon": "person-swimming", "color": "#1A8CFF", "label": "Kolam Renang"},
    "fitness_centre":       {"icon": "dumbbell",        "color": "#196F3D", "label": "Gym / Fitness"},
    "golf_course":          {"icon": "golf-ball",       "color": "#0A3D62", "label": "Golf"},
    "police":               {"icon": "shield",          "color": "#1F618D", "label": "Polisi"},
    "town_hall":            {"icon": "landmark",        "color": "#2471A3", "label": "Kantor Pemerintah"},
    "post_office":          {"icon": "envelope",        "color": "#5DADE2", "label": "Kantor Pos"},
    "library":              {"icon": "book",            "color": "#6C3483", "label": "Perpustakaan"},
    "community_centre":     {"icon": "people-group",    "color": "#3498DB", "label": "Balai Masyarakat"},
    "prison":               {"icon": "lock",            "color": "#717D7E", "label": "Lapas / Penjara"},
    "graveyard":            {"icon": "cross",           "color": "#566573", "label": "Pemakaman"},
    "shelter":              {"icon": "house",           "color": "#85929E", "label": "Shelter"},
    "museum":               {"icon": "landmark",        "color": "#7F8C8D", "label": "Museum"},
    "monument":             {"icon": "monument",        "color": "#6C757D", "label": "Monumen"},
    "attraction":           {"icon": "star",            "color": "#F9A825", "label": "Wisata / Atraksi"},
    "theme_park":           {"icon": "ticket",          "color": "#FFC107", "label": "Taman Hiburan"},
    "tower":                {"icon": "tower-broadcast", "color": "#607D8B", "label": "Menara"},
    "comms_tower":          {"icon": "signal",          "color": "#455A64", "label": "Menara Komunikasi"},
    "village":              {"icon": "map-pin",         "color": "#795548", "label": "Desa / Kelurahan"},
    "city":                 {"icon": "city",            "color": "#5D4037", "label": "Kota"},
    "town":                 {"icon": "map-marker",      "color": "#6D4C41", "label": "Kota Kecil"},
    "general":              {"icon": "circle",          "color": "#9E9E9E", "label": "Umum"},
}

def get_meta(type_tematik: str) -> dict:
    return CATEGORY_META.get(type_tematik, {"icon": "circle", "color": "#9E9E9E", "label": type_tematik.replace("_", " ").title()})


# ── GeoJSON Converter ──────────────────────────────────────────────────────────
def df_to_geojson(dataframe: pd.DataFrame) -> dict:
    features = []
    for _, row in dataframe.iterrows():
        meta = get_meta(row["type_tematik"])
        features.append({
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [float(row["X"]), float(row["Y"])]
            },
            "properties": {
                "id": int(row["OBJECTID"]),
                "code": int(row["code"]),
                "type": row["type_tematik"],
                "nama": row["nama"],
                "icon": meta["icon"],
                "color": meta["color"],
                "label": meta["label"],
            }
        })
    return {"type": "FeatureCollection", "features": features}


# ── Endpoints ──────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"message": "WebGIS Tematik BJB API", "version": "1.0.0", "total_features": len(df)}


@app.get("/api/features")
def get_features(
    type: Optional[str] = Query(None, description="Filter by type_tematik"),
    search: Optional[str] = Query(None, description="Search by nama"),
    bbox: Optional[str] = Query(None, description="Bounding box: minX,minY,maxX,maxY"),
    limit: int = Query(2000, le=5000),
    offset: int = Query(0),
):
    """Return features as GeoJSON FeatureCollection"""
    data = df.copy()

    if type:
        types = [t.strip() for t in type.split(",")]
        data = data[data["type_tematik"].isin(types)]

    if search:
        data = data[data["nama"].str.contains(search, case=False, na=False)]

    if bbox:
        try:
            minx, miny, maxx, maxy = map(float, bbox.split(","))
            data = data[
                (data["X"] >= minx) & (data["X"] <= maxx) &
                (data["Y"] >= miny) & (data["Y"] <= maxy)
            ]
        except Exception:
            raise HTTPException(400, "bbox format: minX,minY,maxX,maxY")

    total = len(data)
    data = data.iloc[offset:offset + limit]

    return {
        "total": total,
        "offset": offset,
        "limit": limit,
        "geojson": df_to_geojson(data)
    }


@app.get("/api/categories")
def get_categories():
    """Return all categories with counts and metadata"""
    counts = df.groupby("type_tematik").size().reset_index(name="count")
    categories = []
    for _, row in counts.iterrows():
        meta = get_meta(row["type_tematik"])
        categories.append({
            "type": row["type_tematik"],
            "count": int(row["count"]),
            **meta
        })
    categories.sort(key=lambda x: -x["count"])
    return {"categories": categories, "total": len(categories)}


@app.get("/api/stats")
def get_stats():
    """Return summary statistics"""
    by_cat = df.groupby("type_tematik").size().sort_values(ascending=False)
    top = [{"type": k, "count": int(v), **get_meta(k)} for k, v in by_cat.head(10).items()]
    return {
        "total_features": len(df),
        "total_categories": df["type_tematik"].nunique(),
        "top_categories": top,
        "bounds": {
            "minX": float(df["X"].min()),
            "minY": float(df["Y"].min()),
            "maxX": float(df["X"].max()),
            "maxY": float(df["Y"].max()),
        },
        "center": [float(df["X"].mean()), float(df["Y"].mean())]
    }


@app.get("/api/feature/{feature_id}")
def get_feature(feature_id: int):
    """Get a single feature by OBJECTID"""
    row = df[df["OBJECTID"] == feature_id]
    if row.empty:
        raise HTTPException(404, f"Feature {feature_id} not found")
    row = row.iloc[0]
    meta = get_meta(row["type_tematik"])
    return {
        "id": int(row["OBJECTID"]),
        "code": int(row["code"]),
        "type": row["type_tematik"],
        "nama": row["nama"],
        "coordinates": [float(row["X"]), float(row["Y"])],
        **meta
    }


@app.get("/api/nearby")
def get_nearby(
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude"),
    radius: float = Query(1.0, description="Radius in km"),
    type: Optional[str] = Query(None),
    limit: int = Query(20, le=100),
):
    """Find features within a radius (km) from a point"""
    def haversine(lat1, lon1, lat2, lon2):
        R = 6371
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
        return R * 2 * math.asin(math.sqrt(a))

    data = df.copy()
    if type:
        data = data[data["type_tematik"].isin(type.split(","))]

    data["distance_km"] = data.apply(
        lambda r: haversine(lat, lon, float(r["Y"]), float(r["X"])), axis=1
    )
    nearby = data[data["distance_km"] <= radius].sort_values("distance_km").head(limit)

    results = []
    for _, row in nearby.iterrows():
        meta = get_meta(row["type_tematik"])
        results.append({
            "id": int(row["OBJECTID"]),
            "nama": row["nama"],
            "type": row["type_tematik"],
            "coordinates": [float(row["X"]), float(row["Y"])],
            "distance_km": round(float(row["distance_km"]), 3),
            **meta
        })
    return {"results": results, "total": len(results), "radius_km": radius}


@app.get("/api/route")
async def get_route(
    start_lat: float = Query(...),
    start_lon: float = Query(...),
    end_lat: float = Query(...),
    end_lon: float = Query(...),
    profile: str = Query("driving", description="driving | walking | cycling"),
):
    """
    Get route using OSRM (Open Source Routing Machine).
    Default uses public OSRM demo server — replace OSRM_BASE_URL for self-hosted.
    """
    OSRM_BASE_URL = os.getenv("OSRM_URL", "https://router.project-osrm.org")
    url = (
        f"{OSRM_BASE_URL}/route/v1/{profile}/"
        f"{start_lon},{start_lat};{end_lon},{end_lat}"
        f"?overview=full&geometries=geojson&steps=true&annotations=false"
    )
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(url)
            data = resp.json()
        if data.get("code") != "Ok":
            raise HTTPException(400, f"OSRM error: {data.get('message', 'Unknown error')}")
        route = data["routes"][0]
        return {
            "distance_m": route["distance"],
            "duration_s": route["duration"],
            "geometry": route["geometry"],
            "steps": [
                {
                    "instruction": s["maneuver"]["type"],
                    "distance_m": s["distance"],
                    "duration_s": s["duration"],
                    "name": s.get("name", ""),
                }
                for leg in route["legs"] for s in leg["steps"]
            ]
        }
    except httpx.RequestError as e:
        raise HTTPException(503, f"Tidak dapat terhubung ke OSRM: {str(e)}")


@app.get("/api/download/kmz")
def download_kmz():
    """Download original KMZ file"""
    if not os.path.exists(KMZ_PATH):
        raise HTTPException(404, "KMZ file not found")
    return FileResponse(KMZ_PATH, filename="tematik_tugaswebgis.kmz", media_type="application/vnd.google-earth.kmz")


@app.get("/api/download/geojson")
def download_geojson(type: Optional[str] = None):
    """Download data as GeoJSON"""
    data = df.copy()
    if type:
        data = data[data["type_tematik"].isin(type.split(","))]
    geojson = df_to_geojson(data)
    return JSONResponse(
        content=geojson,
        headers={"Content-Disposition": "attachment; filename=tematik_bjb.geojson"}
    )