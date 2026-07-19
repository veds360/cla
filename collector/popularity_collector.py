from datetime import (
    datetime,
    timezone,
)


class PopularityCollector:

    def __init__(self):

        pass

    ##########################################################

    @staticmethod
    def _parse_time(timestamp):

        return datetime.strptime(
            timestamp,
            "%Y-%m-%dT%H:%M:%SZ",
        ).replace(
            tzinfo=timezone.utc,
        )

    ##########################################################

    def collect(
        self,
        context,
    ):

        repo = context.repo_data

        now = datetime.now(
            timezone.utc,
        )

        ######################################################
        # Basic statistics
        ######################################################

        stars = repo.get(
            "stargazers_count",
            0,
        )

        forks = repo.get(
            "forks_count",
            0,
        )

        watchers = repo.get(
            "watchers_count",
            0,
        )

        subscribers = repo.get(
            "subscribers_count",
            0,
        )

        ######################################################
        # Repository age
        ######################################################

        created = self._parse_time(
            repo["created_at"]
        )

        repo_age_days = max(
            (now - created).days,
            1,
        )

        repo_age_months = max(
            repo_age_days / 30.44,
            1.0,
        )

        ######################################################
        # Normalized popularity
        ######################################################

        stars_per_month = (
            stars / repo_age_months
        )

        forks_per_month = (
            forks / repo_age_months
        )

        ######################################################

        return {

            "stars": stars,

            "forks": forks,

            "watchers": watchers,

            "subscribers_count": subscribers,

            "repo_age_days": repo_age_days,

            "stars_per_month": stars_per_month,

            "forks_per_month": forks_per_month,

        }