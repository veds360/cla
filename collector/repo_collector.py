# repo_collector.py

from github_client import GitHubClient


class RepoCollector:

    def __init__(self):

        self.client = GitHubClient()

    ##########################################################

    def collect(
        self,
        owner,
        repo,
    ):

        info = self.client.get_repo(
            owner,
            repo,
        )

        default_branch = info.get(
            "default_branch",
            "main",
        )

        return {

            ##################################################
            # Basic information
            ##################################################

            "full_name": info.get(
                "full_name",
                "",
            ),

            "owner": info.get(
                "owner",
                {},
            ).get(
                "login",
                "",
            ),

            "owner_type": info.get(
                "owner",
                {},
            ).get(
                "type",
                "User",
            ),

            "description": info.get(
                "description",
                "",
            ) or "",

            "language": info.get(
                "language",
                "",
            ) or "",

            "topics": info.get(
                "topics",
                [],
            ),

            "license": (
                info.get("license") or {}
            ).get(
                "spdx_id",
                "",
            ),

            ##################################################
            # Repository state
            ##################################################

            "default_branch": default_branch,

            "is_fork": info.get(
                "fork",
                False,
            ),

            "is_archived": info.get(
                "archived",
                False,
            ),

            ##################################################
            # Popularity
            ##################################################

            "stars": info.get(
                "stargazers_count",
                0,
            ),

            "forks": info.get(
                "forks_count",
                0,
            ),

            "watchers": info.get(
                "watchers_count",
                0,
            ),

            "subscribers_count": info.get(
                "subscribers_count",
                0,
            ),

            ##################################################
            # Dates
            ##################################################

            "created_at": info.get(
                "created_at",
            ),

            "updated_at": info.get(
                "updated_at",
            ),

            "pushed_at": info.get(
                "pushed_at",
            ),
        }