import logging
import pandas as pd
from pathlib import Path

def load_existing_checksums(parquet_path):
    """Reads only the checksum column from the existing Parquet file."""
    path = Path(parquet_path)
    if not path.exists():
        logging.info("No existing Parquet file found. Starting fresh.")
        return set()
    try:
        df = pd.read_parquet(path, engine='pyarrow', columns=['checksum'])
        return set(df['checksum'].tolist())
    except Exception as e:
        logging.error(f"Error reading existing Parquet file: {e}")
        return set()

def save_to_parquet(license_dict, output_path):
    """Appends new dictionary records safely into the existing Parquet file."""
    if not license_dict:
        logging.warning("No new data to save to Parquet.")
        return
    
    records = []
    for filename, details in license_dict.items():
        records.append({
            "filename": filename,
            "checksum": details["checksum"],
            "content": details["content"]
        })
    
    new_df = pd.DataFrame(records)
    out_file = Path(output_path)
    
    if out_file.exists():
        try:
            old_df = pd.read_parquet(out_file, engine='pyarrow')
            combined_df = pd.concat([old_df, new_df], ignore_index=True)
            combined_df.drop_duplicates(subset=['checksum'], keep='first', inplace=True)
        except Exception as e:
            logging.error(f"Could not merge tables, rewriting data cleanly: {e}")
            combined_df = new_df
    else:
        out_file.parent.mkdir(parents=True, exist_ok=True)
        combined_df = new_df
        
    combined_df.to_parquet(out_file, engine='pyarrow', index=False)
    logging.info(f"Successfully updated Parquet archive. Total items in file: {len(combined_df)}")
