import csv
import numpy as np
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import dendrogram
from scipy.spatial.distance import pdist, squareform
import math
import geopandas as gpd
import argparse
import sys
import os
from matplotlib.colors import ListedColormap
import matplotlib as mpl
from typing import List, Dict, Any

def load_data(filepath):
    #This function take a string that is a path to a csv file and returns data points in a dictionary
    #Args: filepath (str): Path to the CSV file
    #Returns: a list of dictionaries each representing a row in the csv
    info = []
    with open(filepath, 'r') as csvfile:
        read = csv.DictReader(csvfile)
        for row in read:
            info.append(dict(row))
    return info

def calc_features(row):
    
    # This function take a singular row dictionary and computes the feature vector of a country
    # Args: row: which is a dictionary representing a country
    # Returns: an array of shape (9,) 
    feature = np.zeros(9, dtype=np.float64)
    
    # Extract the features in the specified order
    feature[0] = float(row['child_mort'])
    feature[1] = float(row['exports'])
    feature[2] = float(row['health'])
    feature[3] = float(row['imports'])
    feature[4] = float(row['income'])
    feature[5] = float(row['inflation'])
    feature[6] = float(row['life_expec'])
    feature[7] = float(row['total_fer'])
    feature[8] = float(row['gdpp'])
    
    return feature

def hac(features):
    # This function completes a hierarchial clustering
    # Args: features: list of arrays each being a feature vector
    # Returns: arry with shape (n-1, 4)
    
    num = len(features)
    featuresArray = np.array(features)  
    result = np.zeros((num-1, 4))
    active = list(range(num))
    clusterPoints = {i: [i] for i in range(num)}
    distance_matrix = np.zeros((num, num))


    for i in range(num):
        for j in range(i+1, num):
            dist = np.linalg.norm(featuresArray[i] - featuresArray[j])
            distance_matrix[i, j] = dist
            distance_matrix[j, i] = dist
    
    cluster_distance = {}
    for i in range(num):
        for j in range(i+1, num):
            cluster_distance[(i, j)] = distance_matrix[i, j]
    
    # hierarchical clustering
    for k in range(num - 1):
        min = float('inf')
        merge_i, merge_j = -1, -1
        
        for i in active:
            for j in active:
                if i < j:  
                    key = (i, j)
                    if key in cluster_distance:
                        dist = cluster_distance[key]
                        if (dist < min or 
                            (dist == min and i < merge_i) or
                            (dist == min and i == merge_i and j < merge_j)):
                            min = dist
                            merge_i, merge_j = i, j

        new = num + k
 
        if merge_i < merge_j:
            result[k, 0] = merge_i
            result[k, 1] = merge_j
        else:
            result[k, 0] = merge_j
            result[k, 1] = merge_i
            
        result[k, 2] = min  
        result[k, 3] = len(clusterPoints[merge_i]) + len(clusterPoints[merge_j])  # new size

        clusterPoints[new] = clusterPoints[merge_i] + clusterPoints[merge_j] #merging

        active.remove(merge_i)
        active.remove(merge_j)
        active.append(new)
        
        for other in active:
            if other != new:
                max_distance = float('-inf')
                
                for pointI in clusterPoints[other]:
                    for pointJ in clusterPoints[new]:
                        if pointI < num and pointJ < num:  # Original points
                            dist = distance_matrix[pointI, pointJ]
                            max_distance = max(max_distance, dist)
                
                if other < new:
                    cluster_distance[(other, new)] = max_distance
                else:
                    cluster_distance[(new, other)] = max_distance
    
    return result

def fig_hac(Z, names):
    #This function visualizes hierachial clustering of countries
    #Args: Z: The output from hac function
    #returns: a figure of the dendrogram

    figure = plt.figure()
    dendrogram(Z, labels=names, leaf_rotation=90)
    plt.tight_layout()
    return figure

def normalize_features(features):
    #This function normalizes the vectores with z-scores
    #Args: features: feature vector
    #Returns: A list of feature vectors normalized 
    # Convert list of arrays to a 2D array for easier column operations


    features = np.array(features)
    mean = np.mean(features, axis=0)
    sd = np.std(features, axis=0)
    normalizedFeatures = []
    for feature in features:
        normalized = (feature - mean) / sd
        normalizedFeatures.append(normalized)
    

    return normalizedFeatures

def world_map(Z, names, K_clusters):
    #This function visualizes clustering on world map
    #Args Z: Output for hac function
    #Args names: country names in a list
    #K_clusters: number of clusters
    #Returns: a figure of the world map with the clusters
    
    # Try to load the bundled naturalearth_lowres dataset; newer geopandas
    # releases may remove the bundled helper, so fall back to Natural Earth URL.
    try:
        path = gpd.datasets.get_path('naturalearth_lowres')
        map = gpd.read_file(path)
    except Exception:
        # Fallback: read the Natural Earth countries shapefile from the public S3 URL
        ne_url = 'https://naturalearth.s3.amazonaws.com/110m_cultural/ne_110m_admin_0_countries.zip'
        map = gpd.read_file(ne_url)
    # Ensure we have a consistent 'name' column regardless of source column name
    if 'name' in map.columns:
        src_col = 'name'
    elif 'NAME' in map.columns:
        src_col = 'NAME'
    elif 'admin' in map.columns:
        src_col = 'admin'
    elif 'ADMIN' in map.columns:
        src_col = 'ADMIN'
    elif 'NAME_LONG' in map.columns:
        src_col = 'NAME_LONG'
    else:
        # Fallback: pick the first object/string column
        src_col = None
        for c in map.columns:
            if map[c].dtype == object:
                src_col = c
                break

    if src_col is None:
        raise RuntimeError('Could not find a country name column in the Natural Earth data')

    map['name'] = map[src_col].astype(str).str.strip()
    names = [name.strip() for name in names]
    map['cluster'] = np.nan
    n = len(names)
    clusters = {j: [j] for j in range(n)}

    for step in range(n-K_clusters):
        first = int(Z[step][0])
        second = int(Z[step][1])
        new_cluster = n + step
        if first in clusters and second in clusters:
            clusters[new_cluster] = clusters.pop(first) + clusters.pop(second)
        else:
            print(f"Warning: Cluster {first} or {second} not found at step {step}")
            continue

    for i, (cluster_id, country_indices) in enumerate(clusters.items()):
        for idx in country_indices:
            if idx < len(names): 
                country_name = names[idx]
                matching_countries = map[map['name'] == country_name]
                if not matching_countries.empty:
                    map.loc[map['name'] == country_name, 'cluster'] = i+1  # Use 1-based numbering for better visualization
                else:
                    pass


    color = plt.cm.viridis
    figure, axis = plt.subplots(1, 1, figsize=(10, 6))
    
    map.plot(column='cluster', ax=axis, legend=True, cmap=color, 
               legend_kwds={'label': "Cluster", 'orientation': "vertical"},
               missing_kwds={
                   "color": "lightgrey",  # Set the color of countries without clusters
                   "label": "Other countries"
               })
    
    axis.set_title(f"Hierarchical Clustering - Countries (K={K_clusters})")
    axis.set_axis_off()
    


    if map['cluster'].notna().any(): 
        sm = plt.cm.ScalarMappable(cmap=color, norm=plt.Normalize(
            map['cluster'].min(), 
            map['cluster'].max()
        ))

        sm.set_array([])
        colorBar = figure.colorbar(sm, ax=axis)
        colorBar.set_label('Cluster')
    
    plt.tight_layout()
    return figure


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Run hierarchical clustering on country features and optionally plot results.')
    parser.add_argument('--csv', '-i', help='Path to input CSV file with country data (must contain required columns).')
    parser.add_argument('--k', type=int, default=4, help='Number of clusters for world map visualization (default: 4).')
    parser.add_argument('--dendrogram', action='store_true', help='Save dendrogram to dendrogram.png')
    parser.add_argument('--map', action='store_true', help='Save world map to world_map.png')
    parser.add_argument('--test', action='store_true', help='Run built-in test sequence using Country-data.csv')
    args = parser.parse_args()

    # If user asked for the built-in test, run it and exit early
    if args.test:
        try:
            data = load_data("Country-data.csv")
            features = [calc_features(row) for row in data]
            names = [row["country"] for row in data]
            features_normalized = normalize_features(features)
            np.savetxt("output.txt", features_normalized)
            n = min(20, len(features))
            Z = hac(features[:n])
            fig = fig_hac(Z, names[:n])
            fig.savefig('test_dendrogram.png')
            print('Test run completed: output.txt written and test_dendrogram.png saved')
            sys.exit(0)
        except Exception as e:
            print('Test run failed:', e)
            sys.exit(1)

    # If no CSV provided, but a sample Country-data.csv exists in the repo, use it
    if not args.csv:
        sample = os.path.join(os.path.dirname(__file__), 'Country-data.csv')
        if os.path.exists(sample):
            args.csv = sample
            # Enable outputs by default for the convenience of running without flags
            args.dendrogram = True
            args.map = True
            print(f'No --csv provided. Using sample data: {sample} and saving dendrogram.png and world_map.png')
        else:
            print('No --csv provided. Example usage:')
            print('  python hw4.py --csv path/to/data.csv --dendrogram --map --k 4')
            sys.exit(0)

    try:
        info = load_data(args.csv)
    except Exception as e:
        print(f'Failed to load CSV "{args.csv}": {e}')
        sys.exit(1)

    if len(info) == 0:
        print('Input CSV contained no rows.')
        sys.exit(1)

    # Build names and features
    try:
        names = [row.get('country', row.get('name', '')).strip() for row in info]
        features = [calc_features(row) for row in info]
    except Exception as e:
        print('Error preparing features from CSV rows:', e)
        sys.exit(1)

    norm = normalize_features(features)
    Z = hac(norm)

    if args.dendrogram:
        fig = fig_hac(Z, names)
        fig.savefig('dendrogram.png')
        print('Saved dendrogram.png')

    if args.map:
        fig = world_map(Z, names, args.k)
        fig.savefig('world_map.png')
        print('Saved world_map.png')

