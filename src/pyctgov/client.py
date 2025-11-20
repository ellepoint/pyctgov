import requests
import requests_cache
from ratelimit import limits, sleep_and_retry
from typing import Optional, Dict, Any

class ClinicalTrialsClient:
    """
    Python client for ClinicalTrials.gov API v2.0
    """

    BASE_URL = "https://clinicaltrials.gov/api/v2/"

    def __init__(self,
                 timeout: int = 10,
                 cache_name: str = "pyctgov_cache",
                 cache_expire_after: int = 3600):

        self.session = requests_cache.CachedSession(
            cache_name=cache_name,
            backend='sqlite',
            expire_after=cache_expire_after
        )

        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "pyctgov-client/1.0"
        })
        self.timeout = timeout

    @sleep_and_retry
    @limits(calls=15, period=1)
    def _get(self, endpoint: str, params: Optional[Dict[str, any]] = None) -> requests.Response:
        url = f"{self.BASE_URL}{endpoint}"
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            return response
        except requests.RequestException as e:
            raise RuntimeError(f"API request failed: {e}")

    def get_version_info(self):
        """
        Retrieve version information from the API.
        """
        endpoint = "version"
        response = self._get(endpoint)
        return response.json()

    def get_studies(self,
                       query: Optional[str] = None,
                       status: Optional[str] = None,
                       page_size: int = 10,
                       format: str = "json",
                       **additional_params
     ):
        """
        Search for studies using /studies endpoint based on query parameters.
        """
        endpoint = "studies"
        params = {key.replace('_', '.'): value for key, value in additional_params.items()}

        if query:
            params['query.term'] = query
        if status:
            params['filter.overallStatus'] = status
        
        params['pageSize'] = page_size
        params['format'] = format.lower()

        next_page_token = None
        while True:
            if next_page_token:
                params['pageToken'] = next_page_token
            elif 'pageToken' in params:
                del params['pageToken']
            
            response = self._get(endpoint, params=params)

            if params['format'] == 'json':
                yield response.json().get('studies', [])
                next_page_token = response.json().get('nextPageToken')
            else:
                yield response.text
                next_page_token = response.headers.get('x-next-page-token')
            
            if not next_page_token:
                break
