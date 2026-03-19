import json
import pandas as pd
from odp.client import Client

DATASET_UUID = "5e12dad0-8163-4c52-b469-93c2f70d6382"

cli = Client()
ds = cli.dataset(DATASET_UUID)

print("Fetching all data...")
all_frames = []
for batch in ds.table.select().batches():
    all_frames.append(batch.to_pandas())
    print(f"  Fetched batch of {batch.num_rows} rows")

df = pd.concat(all_frames, ignore_index=True)
print(f"\nTotal rows: {len(df)}")
print(f"\nColumns: {list(df.columns)}")
print(f"\nSample data:")
print(df[['breddegrad', 'lengdegrad', 'indicatorVME', 'indikatorVME', 'antall', 'dato', 'målemetode', 'opphav']].head(10).to_string())
print(f"\nUnique VME indicators (EN): {df['indicatorVME'].unique().tolist()}")
print(f"\nDate range: {df['dato'].min()} to {df['dato'].max()}")
print(f"\nLat range: {df['breddegrad'].min()} to {df['breddegrad'].max()}")
print(f"\nLon range: {df['lengdegrad'].min()} to {df['lengdegrad'].max()}")
print(f"\nAntall (count) range: {df['antall'].min()} to {df['antall'].max()}")

# Save to JSON for HTML
records = df[['breddegrad', 'lengdegrad', 'indicatorVME', 'indikatorVME', 'antall', 
              'dato', 'målemetode', 'opphav', 'toktNummer']].to_dict(orient='records')
with open('data.json', 'w') as f:
    json.dump(records, f)
print(f"\nData saved to data.json ({len(records)} records)")
