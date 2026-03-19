from odp.client import Client

DATASET_UUID = "5e12dad0-8163-4c52-b469-93c2f70d6382"

cli = Client()
ds = cli.dataset(DATASET_UUID)

print("=== DATASET METADATA ===")
try:
    meta = ds.metadata
    print(meta)
except Exception as e:
    print(f"Metadata error: {e}")

print("\n=== TABLE SCHEMA ===")
try:
    import pyarrow as pa
    schema: pa.Schema = ds.table.schema()
    print(schema)
    print("\nField names:", schema.names)
    for field in schema:
        print(f"  {field.name}: {field.type}  metadata={field.metadata}")
except FileNotFoundError as e:
    print("No tabular storage:", e)
except Exception as e:
    print(f"Schema error: {e}")

print("\n=== SAMPLE DATA (first batch) ===")
try:
    for batch in ds.table.select().batches():
        print("Columns:", batch.schema.names)
        print("Rows in batch:", batch.num_rows)
        import pandas as pd
        df = batch.to_pandas()
        print(df.head(5))
        break
except Exception as e:
    print(f"Data error: {e}")
