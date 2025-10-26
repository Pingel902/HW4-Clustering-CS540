## HW4 — Hierarchical Clustering of Countries

Small utility for performing hierarchical clustering on country-level features and visualizing results as a dendrogram and a world map.

### What this does
- Loads country data from a CSV.
- Builds a 9-dimensional feature vector per country (child_mort, exports, health, imports, income, inflation, life_expec, total_fer, gdpp).
- Normalizes features (z-score), runs a single-link hierarchical clustering implementation, and produces:
  - a dendrogram (`dendrogram.png`) and
  - a world map with cluster coloring (`world_map.png`).

### Requirements
- Python 3.8+ (you're using 3.11 in this repo)
- Packages:
  - numpy
  - matplotlib
  - scipy
  - geopandas (recommended via conda-forge on Windows)

On Windows, geopandas has binary dependencies (GDAL, Fiona, pyproj, Shapely). We strongly recommend installing geopandas using conda-forge.

### Recommended install (conda)
Open PowerShell and run:

```powershell
conda install -c conda-forge geopandas matplotlib numpy scipy
```

If you do not have conda, try pip (may fail on Windows if binary deps aren't present):

```powershell
python -m pip install geopandas matplotlib numpy scipy
```

If pip fails installing geopandas because of GDAL/Fiona, fallback to conda-forge.

### CSV input format
The script expects a CSV with the following columns (case-sensitive):

- `country` or `name` (country name used for mapping)
- `child_mort`
- `exports`
- `health`
- `imports`
- `income`
- `inflation`
- `life_expec`
- `total_fer`
- `gdpp`

Example (first line is header):

```csv
country,child_mort,exports,health,imports,income,inflation,life_expec,total_fer,gdpp
Atlantis,10.5,5.2,8.1,6.7,1200,2.1,72.3,1.9,12345
```

### Usage
From the repository folder run (PowerShell examples):

Show usage/help:

```powershell
python hw4.py
```

Run clustering and save both outputs:

```powershell
python hw4.py --csv data.csv --dendrogram --map --k 4
```

- `--csv` / `-i` : path to the CSV file
- `--dendrogram` : save `dendrogram.png`
- `--map` : save `world_map.png`
- `--k` : number of clusters to visualize on the world map (default 4)

### Notes & troubleshooting
- If geopandas import fails with errors about Fiona/GDAL, install via conda-forge.
- If country names in your CSV don't match the names in geopandas' `naturalearth_lowres` dataset, those countries will be left uncolored on the generated map. You can inspect and adapt names by printing the `name` column of the GeoDataFrame.
- The script's `calc_features` function expects numeric values; missing or malformed numbers will raise an exception. If you need robust handling (e.g., filling or dropping missing values), I can add that.

### Want me to do more?
- I can:
  - add robust missing-value handling and column-name mapping,
  - provide a small synthetic CSV generator for quick testing,
  - or update the script to produce interactive plots.

If you'd like any of those, reply with which option.

---
Created for the CS540 HW4 repository.
