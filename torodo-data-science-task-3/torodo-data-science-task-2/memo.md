# Operations Memo: Solar Plant Performance Review (Jul–Oct 2026)

**To:** Operations Manager, Dhoopkiran Mini-Grids  
**From:** Data Science Team  
**Date:** 29 October 2026  
**Subject:** Pre-Winter Control Chart Review — Priority Service Visits & Diesel Cost Impact

## Summary

We analysed daily meter readings from all 12 solar mini-grids (`MG-01` to `MG-12`) from 1 July to 28 October 2026 using weather-adjusted Performance Index (`PI = actual kWh ÷ expected kWh`) control charts built from each plant's July baseline.

- **Healthy & on target (6 plants):** `MG-01`, `MG-03`, `MG-05`, `MG-08`, `MG-10`, `MG-11` are stable with average PI between `0.995` and `1.012`.
- **Resolved faults (2 plants):** `MG-07` (erratic output in August; fixed by inverter replacement on 25 Aug) and `MG-12` (step drop 21 Sep–5 Oct costing ₹16,571; fixed by cooling fan replacement on 6 Oct) are back on target.
- **Data-entry issue only (1 plant):** `MG-02` shows artificial PI swings in Sep–Oct because the operator copied the previous day's meter reading on 14 days. No site repair is needed; retrain operator `OP-021`.

## First Two Plants to Visit

1. **MG-09 (Charogarh, Tendupani — 120 kWp) — Visit First:**  
   `MG-09` has been in a **steady, ongoing decline** since mid-August, dropping from a July average PI of `1.003` to `0.879` in October (`~0.85` in the final week). Because it is our largest array, this slow drift has already lost **2,865 kWh**, costing **₹95,239** in extra diesel back-up (at ₹31.00/kWh in Aug and ₹33.50/kWh from Sep). Likely causes include heavy panel soiling, growing tree/vegetation shading, or progressive string/inverter degradation.

2. **MG-04 (Gondligarh, Kosamdih — 80 kWp) — Visit Second:**  
   `MG-04` suffered a **sudden step drop** on **19 August**, falling from `1.005` to `~0.910` (`-9.5%`, over 5σ below its July limit) and remaining flat there ever since. This unlogged fault has lost **1,977 kWh**, costing **₹65,398** in diesel back-up. A sharp, flat step like this typically points to a blown string fuse, disconnected combiner circuit, or inverter derating.

**Also note — MG-06 (Sajatola, Kosamdih — 120 kWp):** `MG-06` is stable on its chart but has been chronically below target (`0.941` average PI vs `0.97–1.03` target) since 1 July, costing **₹94,633** (`2,930 kWh`) over four months. Schedule a commissioning/shading/soiling audit right after `MG-09` and `MG-04`.

## Routine Change to Catch Faults Within a Week

Add an **automated weekly PI check** every Sunday evening: whenever any plant's 7-day average PI falls below `0.96` or has **7 consecutive days below its July centre line**, automatically alert the operations supervisor. That single rule would have flagged both `MG-09` and `MG-04` within one week of onset instead of two months later, saving over **₹1.3 lakh** in diesel costs.
