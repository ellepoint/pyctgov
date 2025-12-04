# pyctgov

A simple Python client for the [ClinicalTrials.gov API v2.0](https://clinicaltrials.gov/data-api/api).

## Features

- Clean, Pythonic interface to ClinicalTrials.gov API v2.0
- Built-in rate limiting (15 requests/second)
- Automatic response caching with SQLite backend
- Pagination support for large result sets
- Multiple response formats (JSON, CSV, FHIR, RIS, JSON.zip)
- Type hints and enumeration types for common parameters
- Stream results to file for memory-efficient bulk downloads

## Installation

```bash
pip install pyctgov
```

## Quick Start

```python
from pyctgov import ClinicalTrialsClient, StudyStatus, ResponseFormat

# Initialize the client
client = ClinicalTrialsClient()

# Get API version information
version = client.get_version_info()
print(version)

# Search for recruiting diabetes studies
for page in client.get_studies(
    query="diabetes",
    status=StudyStatus.RECRUITING,
    page_size=50
):
    studies = page.get("studies", [])
    for study in studies:
        print(study["protocolSection"]["identificationModule"]["nctId"])

# Get a specific study by NCT ID
study = client.get_single_study(
    nct_id="NCT04280705",
    format=ResponseFormat.JSON
)

# Download all results directly to a file
client.get_studies_to_file(
    output_filepath="studies.jsonl",
    query="cancer",
    status=StudyStatus.COMPLETED,
    page_size=1000
)
```

## API Reference

### ClinicalTrialsClient

Initialize the client with optional configuration:

```python
client = ClinicalTrialsClient(
    timeout=10,                    # Request timeout in seconds (default: 10)
    cache_name="pyctgov_cache",    # SQLite cache file name (default: "pyctgov_cache")
    cache_expire_after=3600        # Cache expiration in seconds (default: 3600)
)
```

### Methods

#### `get_version_info()`

Retrieve API version information.

**Returns:** `dict` with version details

#### `get_studies(query=None, status=None, page_size=10, format=ResponseFormat.JSON, **api_params)`

Search for clinical trials with automatic pagination.

**Parameters:**
- `query` (str, optional): Search query term
- `status` (str, optional): Filter by study status (use `StudyStatus` enum)
- `page_size` (int): Number of results per page (default: 10)
- `format` (str): Response format (default: `ResponseFormat.JSON`)
- `**api_params`: Additional API parameters with underscores converted to dots
  - Example: `filter_ids="NCT1,NCT2"` becomes `filter.ids=NCT1,NCT2`

**Returns:** Generator yielding pages of results

**Example:**
```python
for page in client.get_studies(
    query="alzheimer",
    status=StudyStatus.RECRUITING,
    filter_advanced="AREA[Condition]alzheimer",
    page_size=100
):
    print(f"Found {len(page['studies'])} studies")
```

#### `get_studies_to_file(output_filepath, query=None, status=None, page_size=1000, format=ResponseFormat.JSON, **api_params)`

Fetch all matching studies and stream them directly to a file.

**Parameters:**
- `output_filepath` (str | PathLike): Path to output file
- Other parameters same as `get_studies()`

**Example:**
```python
client.get_studies_to_file(
    output_filepath="cancer_trials.jsonl",
    query="breast cancer",
    status=StudyStatus.RECRUITING,
    page_size=1000
)
```

#### `get_single_study(nct_id, format=ResponseFormat.JSON, fields=None)`

Retrieve a specific study by its NCT ID.

**Parameters:**
- `nct_id` (str): The NCT identifier (e.g., "NCT04280705")
- `format` (str): Response format (default: `ResponseFormat.JSON`)
- `fields` (list[str], optional): Specific fields to retrieve

**Returns:** Study data in requested format

**Example:**
```python
study = client.get_single_study(
    nct_id="NCT04280705",
    fields=["NCTId", "BriefTitle", "OverallStatus"]
)
```

#### `get_single_study_to_file(nct_id, output_filepath, format=ResponseFormat.JSON, fields=None)`

Fetch a single study and write it directly to a file.

**Parameters:**
- `nct_id` (str): The NCT identifier
- `output_filepath` (str | PathLike): Path to output file
- `format` (str): Response format
- `fields` (list[str], optional): Specific fields to retrieve

## Enumerations

The package provides convenient enumerations for common parameter values:

### `StudyStatus`
- `ACTIVE_NOT_RECRUITING`
- `COMPLETED`
- `ENROLLING_BY_INVITATION`
- `NOT_YET_RECRUITING`
- `RECRUITING`
- `SUSPENDED`
- `TERMINATED`
- `WITHDRAWN`
- `AVAILABLE`
- `NO_LONGER_AVAILABLE`
- `TEMPORARILY_NOT_AVAILABLE`
- `APPROVED_FOR_MARKETING`
- `WITHELD`
- `UNKNOWN`

### `StudyType`
- `INTERVENTIONAL`
- `OBSERVATIONAL`
- `EXPANDED_ACCESS`

### `StudyPhase`
- `NA`
- `EARLY_PHASE1`
- `PHASE1`
- `PHASE2`
- `PHASE3`
- `PHASE4`

### `StandardAge`
- `CHILD`
- `ADULT`
- `OLDER_ADULT`

### `ResponseFormat`
- `JSON` - JSON format
- `CSV` - CSV format
- `JSON_ZIP` - Zipped JSON
- `FHIR` - FHIR JSON format
- `RIS` - RIS bibliographic format

## Advanced Usage

### Custom API Parameters

The client supports all ClinicalTrials.gov API parameters. Use underscores in parameter names, which will be automatically converted to dots:

```python
for page in client.get_studies(
    filter_overallStatus="RECRUITING",
    filter_advanced="AREA[StudyType]INTERVENTIONAL",
    query_cond="diabetes",
    query_term="insulin",
    sort="LastUpdatePostDate:desc"
):
    # Process results
    pass
```

### Rate Limiting

The client automatically enforces the API rate limit of 15 requests per second using the `@sleep_and_retry` decorator.

### Caching

Responses are automatically cached using SQLite. The cache helps reduce API calls and improves performance for repeated queries:

```python
# First call hits the API
client.get_version_info()

# Second call returns cached result
client.get_version_info()  # Instant response
```

Customize cache behavior:

```python
client = ClinicalTrialsClient(
    cache_name="my_custom_cache",
    cache_expire_after=7200  # 2 hours
)
```

## Development

### Install development dependencies

```bash
pip install -e ".[dev]"
```

### Run tests

```bash
pytest
```

### Code formatting

```bash
black src/ tests/
ruff check src/ tests/
```

## Requirements

- Python >= 3.11
- requests >= 2.31.0
- requests-cache >= 1.1.0
- ratelimit >= 2.2.1

## License

MIT License - see LICENSE file for details

## Author

Karina Michelle (dev@ellepoint.com)

## Links

- [ClinicalTrials.gov API Documentation](https://clinicaltrials.gov/data-api/api)
- [API v2.0 Migration Guide](https://clinicaltrials.gov/data-api/about-api/migration-guide)
