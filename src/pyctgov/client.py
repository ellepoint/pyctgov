import json
import os

import requests
import requests_cache
from ratelimit import limits, sleep_and_retry

from .enums import ResponseFormat


class ClinicalTrialsClient:
    """
    Python client for ClinicalTrials.gov API v2.0
    """

    BASE_URL = "https://clinicaltrials.gov/api/v2/"

    def __init__(
        self,
        timeout: int = 10,
        cache_name: str = "pyctgov_cache",
        cache_expire_after: int = 3600,
    ):

        self.session = requests_cache.CachedSession(
            cache_name=cache_name, backend="sqlite", expire_after=cache_expire_after
        )

        self.session.headers.update(
            {"Accept": "application/json", "User-Agent": "pyctgov-client/1.0"}
        )
        self.timeout = timeout

    @sleep_and_retry
    @limits(calls=15, period=1)
    def _get(
        self, endpoint: str, params: dict[str, any] | None = None
    ) -> requests.Response:
        url = f"{self.BASE_URL}{endpoint}"
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            return response
        except requests.RequestException as err:
            raise RuntimeError(f"API request failed: {err}") from err

    def get_version_info(self):
        """
        Retrieve version information from the API.
        """
        response = self._get(endpoint="version")
        return response.json()

    def get_studies(
        self,
        query: str | None = None,
        status: str | None = None,
        page_size: int = 10,
        format: str = ResponseFormat.JSON,
        **api_params,
    ):
        """
        Retrieve studies based on query parameters.
        """
        endpoint = "studies"
        params = {key.replace("_", "."): value for key, value in api_params.items()}

        if query:
            params["query.term"] = query
        if status:
            params["filter.overallStatus"] = status

        params["pageSize"] = page_size
        params["format"] = format.lower()

        next_page_token = None
        while True:
            if next_page_token:
                params["pageToken"] = next_page_token
            elif "pageToken" in params:
                del params["pageToken"]

            response = self._get(endpoint, params=params)

            if params["format"] == ResponseFormat.JSON:
                yield response.json()
                next_page_token = response.json().get("nextPageToken")
            else:
                yield response.text
                next_page_token = response.headers.get("x-next-page-token")

            if not next_page_token:
                break

    def get_studies_to_file(
        self,
        output_filepath: str | os.PathLike,
        query: str | None = None,
        status: str | None = None,
        page_size: int = 1000,
        format: str = ResponseFormat.JSON,
        **api_params,
    ):
        """
        Fetches all studies and streams them directly to a file.
        """
        studies_generator = self.get_studies(
            query=query,
            status=status,
            page_size=page_size,
            format=format,
            **api_params,
        )

        try:
            with open(output_filepath, "w", encoding="utf-8") as f:
                for page_of_studies in studies_generator:
                    f.write(
                        (
                            json.dumps(page_of_studies)
                            if format == ResponseFormat.JSON
                            else page_of_studies
                        )
                        + "\n"
                    )

        except OSError as err:
            print(f"Error writing to file: {err}")
            raise RuntimeError(f"File writing failed: {err}") from err

    def get_single_study(
        self,
        nct_id: str,
        format: str = ResponseFormat.JSON,
        fields: list[str] | None = None,
    ) -> dict | None:
        """
        Retrieve data of a specific study by its ID.
        """
        params = {"format": format.lower()}
        if fields:
            params["fields"] = ",".join(fields)

        response = self._get(endpoint=f"studies/{nct_id}", params=params)

        if format in {ResponseFormat.JSON, ResponseFormat.FHIR}:
            return response.json()
        elif format == ResponseFormat.JSON_ZIP:
            return response.content
        else:
            return response.text

    def get_single_study_to_file(
        self,
        nct_id: str,
        output_filepath: str | os.PathLike,
        format: str = ResponseFormat.JSON,
        fields: list[str] | None = None,
    ):
        """
        Fetches a single study by its ID and writes it directly to a file.
        """
        try:
            data = self.get_single_study(nct_id=nct_id, format=format, fields=fields)
            file_mode = "wb" if format == ResponseFormat.JSON_ZIP else "w"
            encoding = None if format == ResponseFormat.JSON_ZIP else "utf-8"
            with open(output_filepath, file_mode, encoding=encoding) as f:
                f.write(
                    json.dumps(data)
                    if format in {ResponseFormat.JSON, ResponseFormat.FHIR}
                    else data
                )

        except OSError as err:
            print(f"Error writing to file: {err}")
            raise RuntimeError(f"File writing failed: {err}") from err
