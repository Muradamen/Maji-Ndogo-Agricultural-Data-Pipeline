"""
field_data_processor.py

This module contains the FieldDataProcessor class for processing agricultural
field data. It supports SQL ingestion, data cleaning, corrections, and enrichment
with external weather station data.

Usage:
    from field_data_processor import FieldDataProcessor

    config_params = {
        'db_path': 'sqlite:///example.db',
        'sql_query': 'SELECT * FROM fields',
        'columns_to_rename': {'oldColumn': 'newColumn'},
        'values_to_rename': {'oldValue': 'newValue'},
        'weather_mapping_csv': 'path/to/weather_data.csv'
    }

    processor = FieldDataProcessor(config_params)
    df = processor.process()
"""

import logging
import pandas as pd
from data_ingestion import create_db_engine, query_data, read_from_web_CSV


class FieldDataProcessor:
    """Class to process agricultural field data."""

    def __init__(self, config_params, logging_level="INFO"):
        self.db_path = config_params['db_path']
        self.sql_query = config_params['sql_query']
        self.columns_to_rename = config_params['columns_to_rename']
        self.values_to_rename = config_params['values_to_rename']
        self.weather_map_data = config_params['weather_mapping_csv']
        self.group_by_columns = config_params.get('group_by_columns', [])
        self.target_columns = config_params.get('target_columns', [])

        self.df = None
        self.engine = None
        self.logging_level = logging_level

        self.initialize_logging(logging_level)

    def initialize_logging(self, logging_level):
        """Initialize logging for the class instance."""
        self.logger = logging.getLogger(__name__ + ".FieldDataProcessor")
        self.logger.propagate = False

        if logging_level.upper() == "DEBUG":
            log_level = logging.DEBUG
        elif logging_level.upper() == "INFO":
            log_level = logging.INFO
        elif logging_level.upper() == "NONE":
            self.logger.disabled = True
            return
        else:
            log_level = logging.INFO

        self.logger.setLevel(log_level)
        if not self.logger.handlers:
            ch = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            ch.setFormatter(formatter)
            self.logger.addHandler(ch)

    def ingest_sql_data(self):
        """Load data from SQL database into a pandas DataFrame."""
        self.engine = create_db_engine(self.db_path)
        self.df = query_data(self.engine, self.sql_query)
        self.logger.info("SQL data ingested successfully.")

    def rename_columns(self):
        """Swap column names as specified in columns_to_rename."""
        col1, col2 = list(self.columns_to_rename.keys())[0], list(
            self.columns_to_rename.values()
        )[0]
        temp_name = "__temp_name__"
        self.df = self.df.rename(columns={col1: temp_name, col2: col1})
        self.df = self.df.rename(columns={temp_name: col2})
        self.logger.info(f"Swapped columns: {col1} and {col2}")

    def apply_corrections(self, column_name='Crop_type', abs_column='Elevation'):
        """Correct crop type values and ensure absolute values for elevation."""
        if abs_column in self.df.columns:
            self.df[abs_column] = self.df[abs_column].abs()

        if column_name in self.df.columns:
            self.df[column_name] = self.df[column_name].apply(
                lambda x: self.values_to_rename.get(x, x)
            ).str.strip()
        self.logger.info(f"Applied value corrections to column: {column_name}")

    def weather_station_mapping(self):
        """Merge weather station mapping data with the main DataFrame."""
        weather_df = read_from_web_CSV(self.weather_map_data)
        if "Unnamed: 0" in weather_df.columns:
            weather_df = weather_df.drop(columns="Unnamed: 0")
        self.df = self.df.merge(weather_df, on='Field_ID', how='left')
        self.logger.info("Weather station data merged successfully.")

    def process(self):
        """
        Execute the full data processing pipeline:
        1. Load SQL data
        2. Rename columns
        3. Apply value corrections
        4. Merge weather station data
        """
        self.ingest_sql_data()
        self.rename_columns()
        self.apply_corrections()
        self.weather_station_mapping()
        self.logger.info("Data processing complete.")
        return self.df
