"""
validate_data.py

This pytest script validates the processed field data to ensure that
the data pipeline has applied all cleaning and correction steps correctly.

Tests include:
- DataFrame shape
- Presence of expected columns
- Non-negative elevation values
- Valid crop types
"""

import pandas as pd

# Load the sample field data CSV
field_df = pd.read_csv('sampled_field_df.csv')


def test_read_field_dataframe_shape():
    """Test that the DataFrame has the expected number of columns."""
    expected_num_columns = 18
    assert field_df.shape[1] == expected_num_columns, (
        f"Field DataFrame shape is not as expected. "
        f"Expected {expected_num_columns} columns, got {field_df.shape[1]}"
    )


def test_field_dataframe_columns():
    """Test that the DataFrame contains all expected columns."""
    expected_columns = [
        'Field_ID', 'Elevation', 'Latitude', 'Longitude', 'Location',
        'Slope', 'Rainfall', 'Min_temperature_C', 'Max_temperature_C',
        'Ave_temps', 'Soil_fertility', 'Soil_type', 'pH', 'Pollution_level',
        'Plot_size', 'Annual_yield', 'Crop_type', 'Standard_yield'
    ]
    missing_columns = [col for col in expected_columns if col not in field_df.columns]
    assert not missing_columns, f"Missing columns in Field DataFrame: {missing_columns}"


def test_field_dataframe_non_negative_elevation():
    """Test that all elevation values are non-negative."""
    negative_count = (field_df['Elevation'] < 0).sum()
    assert negative_count == 0, f"Elevation contains {negative_count} negative values."


def test_crop_types_are_valid():
    """Test that all Crop_type values are valid."""
    valid_crop_types = ['cassava', 'tea', 'wheat', 'potato', 'banana', 'coffee', 'rice', 'maize']
    invalid_crops = field_df.loc[~field_df['Crop_type'].isin(valid_crop_types), 'Crop_type'].unique()
    assert len(invalid_crops) == 0, f"Invalid crop types found in DataFrame: {invalid_crops}"
