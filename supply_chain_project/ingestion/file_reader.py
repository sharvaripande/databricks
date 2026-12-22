from pathlib import Path
import logging
import pandas as pd


logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = {
    "Date",
    "ProductID",
    "Region",
    "ForecastQty"
}

class FileIngestionError(Exception):
    pass #Base exception for file ingestion failures

class FileSchemaError(FileIngestionError):
    pass #"""Raised when the incoming file schema is invalid."""

class EmptyInputFileError(FileIngestionError):
    pass #"""Raised when the input file contains no data."""

# Implement file_reader.py
# Requirements:
# 1. Accept a file path and chunk size.
# 2. Read the CSV using Pandas.
# 3. Use yield to return chunks.
# 4. Validate the mandatory columns.
# 5. Handle missing files and invalid schemas.
# 6. Allow the calling function to process each chunk independently.

def read_demand_file(file_path,chunk_size=100000):

    path=Path(file_path)

    #Validate parameters
    if isinstance(chunk_size,bool) or not isinstance(chunk_size,int):
        raise ValueError("chunk size must be a positive integer")

    if chunk_size<=0:
        raise ValueError("chunk size must be greater than zero")

    if not path.is_file():
        raise FileIngestionError(f"Path is not a file: {path}")

    if path.stat().st_size == 0:
        raise EmptyInputFileError(f"File is empty: {path}")

    read_options = {
        "encoding": "utf-8-sig",
        "encoding_errors": "strict",
        "sep": ",",
        "on_bad_lines": "error",
        "keep_default_na": False,
        "na_values": [""],
        "skip_blank_lines": True
    }

    try:

        #Validate header before processing records
        header = pd.read_csv(
            path,
            nrows=0,
            **read_options
        )

        columns = [str(col).strip() for col in header.columns]

        #Detect duplicate column names after whitespace normalization
        if len(columns) != len(set(columns)):
            raise FileSchemaError(
                f"Duplicate column names found: {columns}"
            )

        missing = REQUIRED_COLUMNS - set(columns)

        extra = set(columns) - REQUIRED_COLUMNS

        if extra:
            logger.warning(
                "Additional columns found in %s:%s",
                path.name,
                sorted(extra)
            )

        logger.info(
            "Starting ingestion: %s",
            path.name
        )

        # Read incrementally
        total_rows = 0

        reader = pd.read_csv(
            path,
            chunksize=chunk_size,
            dtype="string",
            **read_options
        )

        for chunk_number,chunk in enumerate(reader,start=1):

            #Normalize column names
            chunk.columns = [
                str(col).strip()
                for col in chunk.columns
            ]

            if (list(chunk.columns)) != columns:
                raise FileSchemaError(
                    "Column schema changed during ingestion"
                )

            total_rows += len(chunk)

            logger.info(
                "Read chunk %s containing %s rows",
                chunk_number,
                len(chunk)
            )

            yield chunk

        # Detect header only files
        if total_rows == 0:
            raise EmptyInputFileError(
                f"No data records found in {path}"
            )

        logging.info(
            "Completed ingestion of %s total rows %s",
            path.name,
            total_rows
        )

    except(
        FileNotFoundError,
        FileIngestionError
    ):
        raise

    except PermissionError:
        logger.exception("Permission denied: %s", path)
        raise

    except UnicodeDecodeError:
        logger.exception("File encoding error: %s", path)
        raise FileIngestionError(
            f"Invalid file encoding:{path}"
        ) from exc

    except pd.errors.EmptyDataError as exc:
        raise EmptyInputFileError(
            f"File contains no readable header: {path}"
        ) from exc

    except (
        pd.errors.ParserError,
        pd.errors.ParserWarning
    ) as exc:
            logger.exception("CSV parsing failure: %s", path)
            raise FileIngestionError(
                f"Malformed CSV File: {path}"
            ) from exc

    except OSError as exc:
        logger.exception("File system error: %s", path)
        raise FileIngestionError(
            f"Unable to read file {path}"
        ) from exc

    