# views/campus_map.py
# Campus map: more than a map. For every building it shows WHAT and WHO is inside
# (offices with rooms, hours and phones; professors with rooms and office hours),
# with one search box for anything, colored categories, "Walk there" directions,
# a list of buildings that aren't on the map yet, and a team tool to pin them.

import csv
import re
import unicodedata

import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

import helpers
import ui

ui.page_header("Find your way", "Campus map",
               "Search a professor, an office or what you need. See who and what is inside every building, "
               "and get walking directions.")

buildings = helpers.load_buildings()
offices = helpers.load_offices()
if buildings is None or offices is None:
    helpers.waiting_for_data(helpers.BUILDINGS_FILE, helpers.BUILDING_COLUMNS)
    st.stop()
if "category" not in buildings.columns:
    buildings["category"] = ""

# ---------------------------------------------------------------
# 1. Categories: each building gets categories from what is inside it
# ---------------------------------------------------------------
# name -> (pin color for folium, color for the legend, Font Awesome icon name)
CATEGORIES = {
    "Health & safety": ("red", "#D63E2A", "plus"),
    "Dining": ("orange", "#F69730", "utensils"),
    "Academic": ("darkblue", "#0067A3", "graduation-cap"),
    "Offices & services": ("green", "#72B026", "briefcase"),
    "Residences": ("purple", "#D252B9", "house"),
    "Sports": ("cadetblue", "#436978", "dumbbell"),
    "Landmarks": ("gray", "#575757", "flag"),
}
SAFETY_WORDS = ["health center", "security", "ccso", "counseling", "psychiatrist"]


def categories_of(building):
    """Return the list of categories for one building, from the rows inside it."""
    inside = offices[offices["building"] == building]
    found = []
    names = " ".join(inside["name"]).lower()
    extra = ""
    row = buildings[buildings["building"] == building]
    if len(row):
        extra = row.iloc[0]["category"]
    if any(w in names for w in SAFETY_WORDS):
        found.append("Health & safety")
    if (inside["type"] == "dining").any():
        found.append("Dining")
    if (inside["type"] == "professor").any():
        found.append("Academic")
    # Offices & services = any office or service that is not a health/safety one
    services = inside[inside["type"].isin(["office", "service"])]["name"].str.lower()
    if any(not any(w in n for w in SAFETY_WORDS) for n in services):
        found.append("Offices & services")
    if extra == "Residence" or "housing" in names:
        found.append("Residences")
    if extra == "Sports" or "athletics" in names:
        found.append("Sports")
    if extra == "Landmark" or not found:
        found.append("Landmarks")
    return list(dict.fromkeys(found))   # remove duplicates, keep order


def summary_of(building):
    """Short text like '34 professors · 3 offices'."""
    inside = offices[offices["building"] == building]
    n_prof = int((inside["type"] == "professor").sum())
    n_off = int(inside["type"].isin(["office", "service"]).sum())
    n_food = int((inside["type"] == "dining").sum())
    parts = []
    if n_off:
        parts.append(f"{n_off} office{'s' if n_off > 1 else ''}/service{'s' if n_off > 1 else ''}")
    if n_food:
        parts.append(f"{n_food} restaurant{'s' if n_food > 1 else ''}")
    if n_prof:
        parts.append(f"{n_prof} professor{'s' if n_prof > 1 else ''}")
    return " · ".join(parts) if parts else "No details yet"


buildings["categories"] = buildings["building"].apply(categories_of)

# ---------------------------------------------------------------
# 2. Search: one box for a professor, an office or a need
# ---------------------------------------------------------------
def plain(text):
    """Lowercase, no accents: 'Économie' -> 'economie' (so searches match more easily)."""
    return unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode().lower()


offices["_search"] = (offices["name"] + " " + offices["handles"] + " " + offices["notes"] + " "
                      + offices["room"] + " " + offices["building"]).apply(plain)


def search(query):
    """Rows where every word of the query appears; if none, rows with any word."""
    words = [w for w in re.findall(r"[a-z0-9]+", plain(query)) if len(w) > 1]
    if not words:
        return offices.iloc[0:0]
    all_words = offices[offices["_search"].apply(lambda s: all(w in s for w in words))]
    if len(all_words):
        return all_words
    return offices[offices["_search"].apply(lambda s: any(w in s for w in words))]


if "map_selected" not in st.session_state:
    st.session_state.map_selected = None      # the building whose card is open
    st.session_state.map_found = None         # the row the student searched for (to highlight it)
    st.session_state.map_last_click = None

search_col, filter_col = st.columns([1.3, 2])
with search_col:
    query = st.text_input("Search", placeholder="e.g. Houki, Registrar, printing, transcript…",
                          label_visibility="collapsed")
with filter_col:
    shown = st.pills("Show", list(CATEGORIES), selection_mode="multi", default=list(CATEGORIES),
                     label_visibility="collapsed")

if query:
    results = search(query).head(8)
    if len(results) == 0:
        st.caption("Nothing found. Try another word (a name, an office, or what you need).")
    for i, (_, r) in enumerate(results.iterrows()):
        where = ", ".join(x for x in [r["building"], r["room"]] if x) or "location not listed yet"
        label = f"{r['name']}  ·  {where}"
        if st.button(label, key=f"result_{i}", icon=":material/location_on:"):
            st.session_state.map_selected = r["building"] or None
            st.session_state.map_found = r["name"]

# ---------------------------------------------------------------
# 3. The map
# ---------------------------------------------------------------
visible = buildings[buildings["categories"].apply(lambda cats: any(c in (shown or []) for c in cats))]
selected = st.session_state.map_selected

# Legend (colored dots), written in HTML so it matches the pins
legend = " ".join(f'<span style="display:inline-flex;align-items:center;gap:.35rem;margin-right:1rem;'
                  f'font-size:.85rem;color:#425B76"><span style="width:.7rem;height:.7rem;border-radius:50%;'
                  f'background:{CATEGORIES[c][1]}"></span>{c}</span>' for c in CATEGORIES)
st.markdown(legend, unsafe_allow_html=True)

map_col, card_col = st.columns([1.6, 1])

with map_col:
    center, zoom = [33.5396, -5.1068], 17           # the main campus
    if selected in list(buildings["building"]):
        row = buildings[buildings["building"] == selected].iloc[0]
        center, zoom = [row["latitude"], row["longitude"]], 18

    campus = folium.Map(location=center, zoom_start=zoom, tiles="OpenStreetMap")   # free map tiles
    folium.TileLayer("Esri.WorldImagery", name="Satellite").add_to(campus)
    for _, b in visible.iterrows():
        first = b["categories"][0]
        color, _, icon = CATEGORIES[first]
        if b["building"] == selected:
            color, icon = "black", "star"
        folium.Marker(
            [b["latitude"], b["longitude"]],
            tooltip=b["building"],     # keep only the name: we use it to know which pin was clicked
            popup=folium.Popup(f"<b>{b['building']}</b><br>{summary_of(b['building'])}", max_width=260),
            icon=folium.Icon(color=color, icon=icon, prefix="fa"),
        ).add_to(campus)
    folium.LayerControl(position="topright").add_to(campus)
    clicked = st_folium(campus, height=560, use_container_width=True, key="campus_map",
                        returned_objects=["last_object_clicked_tooltip"])

# A click on a pin opens that building's card (only when the click is new)
click = (clicked or {}).get("last_object_clicked_tooltip")
if click and click != st.session_state.map_last_click:
    st.session_state.map_last_click = click
    st.session_state.map_selected = click
    st.session_state.map_found = None
    st.rerun()

# ---------------------------------------------------------------
# 4. The building card: who and what is inside
# ---------------------------------------------------------------
def show_card(building):
    inside = offices[offices["building"] == building]
    st.markdown(f'<div class="bz-card-title" style="font-size:1.6rem">{building}</div>', unsafe_allow_html=True)
    cats = categories_of(building)
    st.markdown(" ".join(f'<span style="background:{CATEGORIES[c][1]}1A;color:{CATEGORIES[c][1]};border-radius:999px;'
                         f'padding:.15rem .6rem;font-size:.8rem;font-weight:600;margin-right:.3rem">{c}</span>'
                         for c in cats), unsafe_allow_html=True)
    st.caption(summary_of(building))

    pin = buildings[buildings["building"] == building]
    if len(pin):
        lat, lon = pin.iloc[0]["latitude"], pin.iloc[0]["longitude"]
        st.link_button("Walk there (Google Maps)", icon=":material/directions_walk:", type="primary",
                       url=f"https://www.google.com/maps/dir/?api=1&destination={lat},{lon}&travelmode=walking")
    else:
        st.info("This building isn't on the map yet. Its location is coming soon.")

    found = st.session_state.map_found
    if found:
        hit = inside[inside["name"] == found]
        if len(hit):
            h = hit.iloc[0]
            details = " · ".join(x for x in [h["room"], h["hours"] and f"Hours: {h['hours']}", h["phone"], h["email"]] if x)
            st.success(f"**{h['name']}**  \n{details}")

    places = inside[inside["type"] != "professor"]
    if len(places):
        st.markdown("**Offices, services and restaurants**")
        for _, p in places.iterrows():
            line = " · ".join(x for x in [p["room"], p["hours"], p["phone"], p["email"]] if x)
            st.markdown(f"- **{p['name']}**  \n  <span style='color:#425B76;font-size:.9rem'>{line}</span>",
                        unsafe_allow_html=True)

    profs = inside[inside["type"] == "professor"]
    if len(profs):
        st.markdown(f"**Professors ({len(profs)})**")
        table = pd.DataFrame({
            "Name": profs["name"],
            "Title": profs["handles"].str.split(",").str[0],
            "Office": profs["room"],
            "Office hours": profs["hours"],
            "Phone": profs["phone"],
            "Email": profs["email"],
        })
        st.dataframe(table, hide_index=True, height=min(38 + 35 * len(table), 330), width="stretch")
    if len(inside) == 0:
        st.caption("We don't have information about what is inside this building yet.")


with card_col:
    if selected:
        with st.container(border=True, key="card_building"):
            show_card(selected)
    else:
        with st.container(border=True, key="card_help"):
            st.markdown('<div class="bz-card-title">Click a pin or search</div>', unsafe_allow_html=True)
            st.caption("Click any pin on the map to see the offices and professors inside, with rooms and hours. "
                       "Use the layer button (top right of the map) to switch to the satellite view.")

# ---------------------------------------------------------------
# 5. Buildings we know about but can't place on the map yet
# ---------------------------------------------------------------
known = set(buildings["building"])
missing = (offices[(offices["building"] != "") & ~offices["building"].isin(known)]
           .groupby("building").size().sort_values(ascending=False))
if len(missing):
    ui.section("Coming soon", "Not on the map yet")
    st.caption("We know what's inside these buildings, but not their exact location yet. Click one to see its card.")
    cols = st.columns(4)
    for i, (b, _) in enumerate(missing.items()):
        if cols[i % 4].button(f"{b} · {summary_of(b)}", key=f"missing_{b}", width="stretch"):
            st.session_state.map_selected = b
            st.session_state.map_found = None
            st.rerun()

# ---------------------------------------------------------------
# 6. For the team: pin a building with your phone's location
# ---------------------------------------------------------------
with st.expander("For the team: pin a building on the map"):
    st.caption("Stand right next to the building, choose it, then tap “Use my location”. "
               "On a phone, the app must be opened with https (see docs/PIN_TOOL.md).")
    choices = sorted(set(missing.index) | known | {"Building 2", "Building 3", "Building 33", "Building 58", "Building 63"})
    target = st.selectbox("Building", choices, index=0)
    from streamlit_js_eval import get_geolocation
    if st.toggle("Use my location"):
        spot = get_geolocation(component_key="pin_location")
        if spot and "coords" in spot:
            lat, lon, acc = spot["coords"]["latitude"], spot["coords"]["longitude"], spot["coords"].get("accuracy", 0)
            st.write(f"Your location: **{lat:.6f}, {lon:.6f}** (accuracy about {acc:.0f} m)")
            if acc and acc > 30:
                st.warning("The accuracy is low. Go outside, wait a few seconds and try again.")
            if st.button(f"Save this location for {target}", type="primary"):
                rows = list(csv.DictReader(open(helpers.BUILDINGS_FILE, encoding="utf-8")))
                rows = [r for r in rows if r["building"] != target]
                rows.append({"building": target, "latitude": f"{lat:.7f}", "longitude": f"{lon:.7f}", "category": ""})
                with open(helpers.BUILDINGS_FILE, "w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=["building", "latitude", "longitude", "category"])
                    writer.writeheader()
                    writer.writerows(rows)
                st.success(f"Saved. {target} is now on the map.")
                st.session_state.map_selected = target
        else:
            st.caption("Waiting for your location… (your browser may ask for permission)")

    # Plan B: paste coordinates (in Google Maps on a phone: press and hold on the spot, then copy the numbers)
    pasted = st.text_input("Or paste coordinates", placeholder="33.5401, -5.1066")
    numbers = re.findall(r"-?\d+\.\d+", pasted)
    if len(numbers) >= 2 and st.button(f"Save pasted coordinates for {target}"):
        lat, lon = float(numbers[0]), float(numbers[1])
        if not (33.50 < lat < 33.56 and -5.15 < lon < -5.08):
            st.error("These coordinates are not in Ifrane. Check them and try again.")
        else:
            rows = list(csv.DictReader(open(helpers.BUILDINGS_FILE, encoding="utf-8")))
            rows = [r for r in rows if r["building"] != target]
            rows.append({"building": target, "latitude": f"{lat:.7f}", "longitude": f"{lon:.7f}", "category": ""})
            with open(helpers.BUILDINGS_FILE, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["building", "latitude", "longitude", "category"])
                writer.writeheader()
                writer.writerows(rows)
            st.success(f"Saved. {target} is now on the map.")
