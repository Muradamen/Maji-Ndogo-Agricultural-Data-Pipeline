"""
weather_data_processor.py

This module contains the WeatherDataProcessor class for processing raw weather
station data. It downloads the CSV files, extracts numeric measurements from text
messages, and returns a clean DataFrame ready for analysis.

Usage:
    from weather_data_processor import WeatherDataProcessor

    config_params = {
        'weather_csv_path': 'https://raw.githubusercontent.com/Explore-AI/Public-Data/master/Maji_Ndogo/Weather_station_data.csv',
        'weather_mapping_csv': 'https://raw.githubusercontent.com/Explore-AI/Public-Data/master/Maji_Ndogo/Weather_data_field_mapping.csv',
        'regex_patterns': {
            'Rainfall': r'(\d+(\.\d+)?)\s?mm',
            'Temperature': r'(\d+(\.\d+)?)\s?C',
            'Pollution_level': r'=\s*(-?\d+(\.\d+)?)|Pollution at \s*(-?\d+(\.\d+)?)'
        }
    }

    processor = WeatherDataProcessor(config_params)
    weather_df = processor.process()
"""

import re
import pandas as pd
import logging
from data_ingestion import read_from_web_CSV


class WeatherDataProcessor:
    """Class to process weather station data."""

    def __init__(self, config_params, logging_level="INFO"):
        self.weather_csv_path = config_params['weather_csv_path']
        self.weather_mapping_csv = config_params['weather_mapping_csv']
        self.regex_patterns = config_params['regex_patterns']

        self.df = None
        self.mapping_df = None
        self.logger = None
        self.logging_level = logging_level

        self._initialize_logging(logging_level)

    def _initialize_logging(self, logging_level):
        """Set up logging for this class instance."""
        self.logger = logging.getLogger(__name__ + ".WeatherDataProcessor")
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

    def _extract_measurement(self, message):
        """
        Extract numeric measurement values from a message string using regex.

        Parameters:
            message (str): The message containing measurement data.

        Returns:
            tuple: (Measurement type, numeric value) or (None, None) if no match.
        """
        for key, pattern in self.regex_patterns.items():
            match = re.search(pattern, message)
            if match:
                return key, float(next((x for x in match.groups() if x is not None)))
        return None, None

    def process(self):
        """
        Process the weather data:
        1. Load weather CSV and mapping CSV
        2. Extract numeric measurements from messages
        3. Return a cleaned DataFrame
        """
        self.logger.info("Loading weather station data...")
        self.df = read_from_web_CSV(self.weather_csv_path)
        self.mapping_df = read_from_web_CSV(self.weather_mapping_csv)

        self.logger.info("Extracting measurements from messages...")
        result = self.df['Message'].apply(self._extract_measurement)
        self.df['Measurement'] = result.apply(lambda x: x[0])
        self.df['Value'] = result.apply(lambda x: x[1])

        self.logger.info("Weather data processing complete.")
        return self.df
