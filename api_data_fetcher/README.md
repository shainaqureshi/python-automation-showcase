# API Data Fetcher

Automated data extraction from APIs with robust error handling and retry logic.

## Features

- **Retry Logic**: Exponential backoff for failed requests
- **Error Handling**: Comprehensive exception handling
- **Data Transformation**: Converts API responses to structured formats
- **Automated Saving**: Timestamped file outputs
- **Logging**: Detailed activity logs

## Usage

```python
from fetcher import APIDataFetcher

# Initialize fetcher
fetcher = APIDataFetcher(
    base_url="https://api.example.com",
    output_dir="./data"
)

# Fetch and save data
fetcher.run(
    endpoint="your-endpoint",
    params={"key": "value"},
    filename="output.csv"
)
```

## Example

The included example demonstrates fetching data from a public API (JSONPlaceholder) and saving it to CSV format.

Run the example:
```bash
python fetcher.py
```

## Customization

Extend the `transform_data()` method to handle your specific API response structure.
