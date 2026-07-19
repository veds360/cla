import time
import requests

from config import (
    BASE_URL,
    HEADERS,
    REQUEST_TIMEOUT,
    MAX_RETRIES,
    RETRY_DELAY,
)


class GitHubClient:

    def __init__(self):

        self.session = requests.Session()
        self.session.headers.update(
            HEADERS
        )

    ##########################################################
    # Core Request
    ##########################################################

    def _request(
        self,
        url,
        params=None,
    ):

        retries = 0

        while retries < MAX_RETRIES:

            try:

                response = self.session.get(
                    url,
                    params=params,
                    timeout=REQUEST_TIMEOUT,
                )

            except requests.RequestException:

                retries += 1

                time.sleep(
                    RETRY_DELAY * retries
                )

                continue

            ##################################################
            # Success
            ##################################################

            if response.status_code == 200:

                return response.json()

            ##################################################
            # Rate limit
            ##################################################

            if response.status_code == 403:

                remaining = response.headers.get(
                    "X-RateLimit-Remaining"
                )

                if remaining == "0":

                    reset = int(
                        response.headers.get(
                            "X-RateLimit-Reset",
                            time.time() + 60,
                        )
                    )

                    sleep_time = max(
                        reset - time.time(),
                        1,
                    )

                    print(
                        f"Rate limit reached. Sleeping {sleep_time:.0f}s..."
                    )

                    time.sleep(
                        sleep_time
                    )

                    continue

                retries += 1

                time.sleep(
                    RETRY_DELAY * retries
                )

                continue

            ##################################################
            # Retry on server errors
            ##################################################

            if response.status_code in (

                500,
                502,
                503,
                504,

            ):

                retries += 1

                time.sleep(
                    RETRY_DELAY * retries
                )

                continue

            ##################################################

            response.raise_for_status()

        raise RuntimeError(
            f"Failed GET {url}"
        )

    ##########################################################
    # Generic Pagination
    ##########################################################

    def _paginated_request(
        self,
        url,
        params=None,
        per_page=100,
        max_items=None,
        max_pages=None,
    ):

        if params is None:

            params = {}

        page = 1

        results = []

        while True:
            if (
                max_pages is not None
                and
                page > max_pages
            ):
                break

            current_params = dict(params)

            current_params.update({

                "per_page": per_page,
                "page": page,

            })

            data = self._request(
                url,
                current_params,
            )

            ##################################################

            if not data:

                break

            ##################################################

            if isinstance(
                data,
                list,
            ):

                results.extend(
                    data
                )

                if len(data) < per_page:

                    break

            else:

                results.append(
                    data
                )

                break

            ##################################################

            if (

                max_items is not None

                and

                len(results) >= max_items

            ):

                return results[:max_items]

            ##################################################

            page += 1

        return results

    ##########################################################
    # Repository
    ##########################################################

    def get_repo(
        self,
        owner,
        repo,
    ):

        return self._request(
            f"{BASE_URL}/repos/{owner}/{repo}"
        )

    ##########################################################
    # README
    ##########################################################

    def get_readme(
        self,
        owner,
        repo,
    ):

        return self._request(
            f"{BASE_URL}/repos/{owner}/{repo}/readme"
        )

    ##########################################################
    # Repository Tree
    ##########################################################

    def get_tree(
        self,
        owner,
        repo,
        branch,
    ):

        return self._request(

            f"{BASE_URL}/repos/{owner}/{repo}/git/trees/{branch}",

            params={
                "recursive": 1,
            },

        )

    ##########################################################
    # File Contents
    ##########################################################

    def get_contents(
        self,
        owner,
        repo,
        path,
    ):

        return self._request(

            f"{BASE_URL}/repos/{owner}/{repo}/contents/{path}"

        )

    ##########################################################
    # Commits
    ##########################################################

    def get_all_commits(
        self,
        owner,
        repo,
    ):

        return self._paginated_request(

            f"{BASE_URL}/repos/{owner}/{repo}/commits",
            max_pages=10,

        )

    ##########################################################
    # Contributors
    ##########################################################

    def get_all_contributors(
        self,
        owner,
        repo,
    ):

        return self._paginated_request(

            f"{BASE_URL}/repos/{owner}/{repo}/contributors",
            max_pages=5,

        )

    ##########################################################
    # Releases
    ##########################################################

    def get_all_releases(
        self,
        owner,
        repo,
    ):

        return self._paginated_request(

            f"{BASE_URL}/repos/{owner}/{repo}/releases",
            max_pages=5,

        )

    ##########################################################
    # Issues
    ##########################################################

    def get_all_issues(
        self,
        owner,
        repo,
        state="all",
    ):

        return self._paginated_request(

            f"{BASE_URL}/repos/{owner}/{repo}/issues",

            params={
                "state": state,
            },
            max_pages=5,

        )

    ##########################################################
    # Pull Requests
    ##########################################################

    def get_all_pulls(
        self,
        owner,
        repo,
        state="all",
    ):

        return self._paginated_request(

            f"{BASE_URL}/repos/{owner}/{repo}/pulls",

            params={
                "state": state,
            },
            max_pages=5,
        )