# Smart Crop Advisor

Rebuild of Avishkar Mulik's original Streamlit **Crop Recommender**
([Avishkar0308/crop-recommender](https://github.com/Avishkar0308/crop-recommender)),
now a fast static web app — no sleeping server.

**Live:** https://avishkar0308.github.io/avishkar-profile/crop-advisor/

## What it does
- **Location:** GPS button, Indian village/district search (Open-Meteo geocoding,
  free, no key), Leaflet/OpenStreetMap map — tap or drag the pin.
- **Soil auto-detection (no soil test needed):** the farmer enters no soil
  values. Bundled India region soil profiles give an instant estimate from
  coordinates; ISRIC SoilGrids REST v2 (free, no key) then refines pH,
  nitrogen, organic carbon, clay/sand/silt and CEC (0-15 cm, depth-weighted;
  unit conversion via API `d_factor`: pH/10, nitrogen cg/kg->g/kg,
  SOC dg/kg->g/kg, texture g/kg->%, CEC mmol/kg->cmol/kg) in the background,
  sampling nearby farmland offsets if the pin is urban/no-data, with
  timeout + localStorage cache. SoilGrids has no phosphorus/potassium, so
  P/K are shown only as Low/Medium/High status estimated transparently from
  texture, CEC, organic carbon, pH and region (representative model values
  25/45/70). SoilGrids can be slow (19-78 s observed) and returns nulls for
  some pins (e.g. Pune city and Shirur), so the region profile is the
  reliability layer and the UI always shows source + confidence.
  Optional collapsed "I know my soil values" correction exists but is
  never required.
- **Live weather:** Open-Meteo forecast API fills temperature, humidity and
  rainfall for the pinned farm (source + timestamp shown; manual fallback).
- **Landing page:** farmer-first hero ("Location dalo, mitti aur mausam hum
  samjhenge"), 3-step how-it-works, trust points, crop photo strip.
- **Top-3 crops:** Compact Random Forest trained on `Crop_recommendation.csv`
  (2,200 rows, 22 crops), adjusted by season (Kharif/Rabi/Zaid), irrigation
  and soil type. Each crop shows match score, plain-language reasons, risks,
  sowing window, duration, water need and Hindi/Marathi name.
- **Fertilizer planner:** rule-based Urea / DAP-or-SSP / MOP quantities in
  kg per acre and total, split-dose schedule by growth stage, with warnings
  for expected heavy rain, high temperature, sandy soil and pH extremes.
  General guidance only — a soil test only improves exact dose; it is not
  required to use the app.

## Model evaluation (analysis.py)
Stratified 5-fold CV + 80/20 stratified hold-out:

| Model | CV accuracy | CV macro-F1 | Hold-out accuracy |
|---|---|---|---|
| Random Forest | 99.5% | 0.995 | 99.3% |
| Extra Trees | 99.3% | 0.993 | 99.6% |
| Gaussian Naive Bayes | 99.5% | 0.995 | 99.6% |

A compact Random Forest (60 trees, depth<=10, CV 99.5%) is exported to `model.json` and runs exactly in the
browser. Match score = forest vote share adjusted for season, irrigation and soil type.
99.5% is benchmark performance, not a field-trial claim.

## Fertilizer rules (transparent)
Typical nutrient demand (kg/ha N-P2O5-K2O) per crop → per acre → reduced by
soil supply estimated from auto-detected N/P/K status categories
(Low/Medium/High -> 0.25/0.55/0.85 credit score; up to 60% credit, minimum 15% of
demand) → converted to products: DAP 18-46-0 (SSP 0-16-0 for legumes/high-N
soil), Urea 46% N for the remainder, MOP 60% K2O. Nitrogen split
35/40/25 (25/40/35 on sandy soil).

## Run locally
```bash
python -m http.server 8000   # then open /crop-advisor/
python analysis.py Crop_recommendation.csv   # retrain, writes model.json
```

## Stack
HTML/CSS/JS, Leaflet + OpenStreetMap, Open-Meteo + ISRIC SoilGrids (free, no key),
Python + scikit-learn for training. Everything free; hosted on GitHub Pages.
