import requests
import pandas as pd

# Example genome IDs - replace with your actual list
genome_ids = ["1163385.3", "1203605.3", "1401685.3"]

# Initialize dataframe
df = pd.DataFrame(columns=["search_term"] + genome_ids)
search_terms = ["SOD1"]

# Populate DataFrame with initial False values
for term in search_terms:
    row = {"search_term": term}
    for gid in genome_ids:
        row[gid] = False
    df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)

# Perform API queries
for search_term in search_terms:
    print(f"Searching for: {search_term}")

    query = f'keyword({search_term})'  # or 'gene(...)' or 'product(...)'

    response = requests.get(
        "https://www.bv-brc.org/api/genome_feature/",
        params={
            "http_accept": "application/json",
            "q": query,
            "select": "feature_id,genome_id,accession,annotation,product,gene,start,end,strand,patric_id",
            "limit": 25000
        }
    )

    if response.status_code != 200:
        print(f"API error: {response.status_code} for {search_term}")
        continue

    features = response.json()

    for feature in features:
        genome_id = feature.get("genome_id")
        if genome_id in genome_ids:
            df.loc[df["search_term"] == search_term, genome_id] = True

# Save results
df.to_csv("sod1_search_results.csv", index=False)
print("Results saved to sod1_search_results.csv")
