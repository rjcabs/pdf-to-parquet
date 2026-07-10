import logging
from pathlib import Path

# Import clean functional parts from your custom module
from pipeline_utils.crypto import get_md5_hash
from pipeline_utils.extractor import check_pdf_type, extract_pdf_data
from pipeline_utils.storage import load_existing_checksums, save_to_parquet

logging.basicConfig(level=logging.INFO)

def license_to_dict(path, existing_checksums):
    path = Path(path)
    license_dict = {}
    pdf_files = list(path.glob("*.pdf"))
    
    for file in pdf_files:
        try:
            checksum = get_md5_hash(file)
            
            if checksum in existing_checksums:
                logging.info(f"Skipping {file.name} - Checksum [{checksum}] already processed.")
                if "_digital.pdf" not in file.name and "_scanned.pdf" not in file.name:
                    file.unlink() # Cleanup duplicate raw file copy
                continue

            if "_digital.pdf" in file.name or "_scanned.pdf" in file.name:
                continue
            
            pdf_type = check_pdf_type(file)
            new_filename = f"{checksum}_{pdf_type}.pdf"
            new_file_path = file.with_name(new_filename)
            
            if file != new_file_path:
                if new_file_path.exists():
                    file.unlink()
                    file = new_file_path
                else:
                    logging.info(f"Renaming {file.name} to {new_filename}")
                    file = file.rename(new_file_path)
            
            if pdf_type == "scanned":
                logging.info(f"Skipping text extraction for scanned document: {file.name}")
                content = [{"page": 1, "content": "[Scanned Document - Text Extraction Skipped]"}]
            else:
                content = extract_pdf_data(file)
            
            license_dict[file.name] = {
                'content': content,
                'checksum': checksum
            }
           
        except Exception as e:
            logging.error(f'An error occurred processing {file.name}: {e}')
            
    return license_dict


if __name__ == '__main__':
    license_path_str = r'D:\Projects\license-scraper-pipeline\files'
    parquet_file_path = r'D:\Projects\license-scraper-pipeline\parquet\licenses.parquet'
    
    historical_checksums = load_existing_checksums(parquet_file_path)
    license_dict = license_to_dict(license_path_str, historical_checksums)
    save_to_parquet(license_dict, parquet_file_path)
