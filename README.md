# Country Clustering Analysis Tool

A sophisticated Python application that performs hierarchical agglomerative clustering (HAC) on country-level socio-economic data. This tool helps identify patterns and similarities between different nations based on various development indicators, visualizing the results through both dendrograms and interactive world maps.

## Overview
- Loads country data from a CSV.
- Builds a 9-dimensional feature vector per country (child_mort, exports, health, imports, income, inflation, life_expec, total_fer, gdpp).
- Normalizes features (z-score), runs a single-link hierarchical clustering implementation, and produces:
  - a dendrogram (`dendrogram.png`) and
  - a world map with cluster coloring (`world_map.png`).

## Technical Details

### Implementation Features
- **Clustering Algorithm**: Uses complete-linkage hierarchical agglomerative clustering
- **Feature Normalization**: Implements z-score normalization for fair comparison
- **Distance Metric**: Euclidean distance for feature vector comparison
- **Visualization Options**: Supports both hierarchical (dendrogram) and geographical (world map) visualizations
- **Customizable Clustering**: Adjustable number of clusters for different analysis needs

### Requirements
- Python 3.8+ (tested with Python 3.11)
- Required Python packages:
  - numpy: For numerical computations and array operations
  - matplotlib: For generating visualizations
  - scipy: For hierarchical clustering algorithms
  - geopandas: For geographical data processing and mapping (recommended via conda-forge on Windows)

Note: On Windows, geopandas has binary dependencies (GDAL, Fiona, pyproj, Shapely). Installing via conda-forge is strongly recommended.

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

## Data Format and Features

### Input Data Format
The application expects a CSV file with the following columns (case-sensitive):

#### Required Columns
- `country` or `name`: Country identifier used for mapping
- `child_mort`: Child mortality rate
- `exports`: Export levels
- `health`: Healthcare expenditure
- `imports`: Import levels
- `income`: Average income
- `inflation`: Inflation rate
- `life_expec`: Life expectancy
- `total_fer`: Total fertility rate
- `gdpp`: GDP per capita

#### Sample Data Format
```csv
country,child_mort,exports,health,imports,income,inflation,life_expec,total_fer,gdpp
CountryA,10.5,5.2,8.1,6.7,1200,2.1,72.3,1.9,12345
```

### Feature Processing
- All features are normalized using z-scores to ensure equal weighting
- Missing values should be handled before input
- Numerical values are required for all indicators

## Usage Guide

### Basic Commands
From the repository folder, run:

```powershell
# Show help and usage information
python hw4.py

# Run clustering with all visualizations
python hw4.py --csv data.csv --dendrogram --map --k 4

# Run test sequence with sample data
python hw4.py --test
```

### Command Line Arguments
- `--csv` / `-i`: Path to input CSV file
- `--dendrogram`: Generate and save dendrogram visualization
- `--map`: Generate and save world map visualization
- `--k`: Number of clusters for world map (default: 4)
- `--test`: Run built-in test sequence using sample data

### Output Files
- `dendrogram.png`: Hierarchical clustering visualization
- `world_map.png`: Geographic visualization of clusters
- `output.txt`: Normalized feature vectors (when using --test)

## Troubleshooting

### Common Issues
1. **Package Installation**
   - If geopandas fails to install via pip, use conda-forge:
   ```powershell
   conda install -c conda-forge geopandas matplotlib numpy scipy
   ```

2. **Data Mapping**
   - Country names must match geopandas' `naturalearth_lowres` dataset
   - Unmatched countries appear uncolored in the world map
   - Use the test dataset as a reference for name formatting

3. **Data Quality**
   - All feature columns must contain valid numerical values
   - Missing or malformed data will raise exceptions
   - Pre-process your data to handle missing values

### Best Practices
- Verify country names match the mapping dataset
- Ensure all numerical values are properly formatted
- Use the test mode to verify functionality
- Start with small datasets when testing new features

## Contact and Support

For issues, feature requests, or contributions, please:
1. Open an issue in the repository
2. Provide sample data if relevant
3. Include error messages and system details

---
Created for CS540 HW4 - Hierarchical Clustering Analysis
