from collections import Counter
from datetime import (
    datetime,
    timezone,
    timedelta,
)


class ContributorCollector:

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

        contributors = context.get_contributors()

        commits = context.get_commits()

        now = datetime.now(
            timezone.utc,
        )

        ######################################################
        # Total contributors
        ######################################################

        total_contributors = len(
            contributors
        )

        ######################################################
        # Last 90 days
        ######################################################

        recent = set()

        ######################################################
        # Contribution counts
        ######################################################

        contribution_counter = Counter()

        for commit in commits:

            author = commit.get(
                "author"
            )

            if author is None:

                continue

            login = author.get(
                "login"
            )

            if login is None:

                continue

            ##################################################

            contribution_counter[
                login
            ] += 1

            ##################################################

            # commit_time = self._parse_time(

            #     commit["commit"][
            #         "committer"
            #     ]["date"]

            # )
            try:

                commit_time = self._parse_time(
                    commit["commit"]["committer"]["date"]
                )

            except Exception:

                continue

            if (

                now - commit_time

            ).days <= 90:

                recent.add(
                    login
                )

        ######################################################
        # Bus factor
        ######################################################

        total_commits = sum(
            contribution_counter.values()
        )

        if total_commits == 0:

            bus_factor = 0

            diversity = 0.0

        else:

            ##################################################

            sorted_counts = sorted(

                contribution_counter.values(),

                reverse=True,

            )

            ##################################################
            # Bus factor
            ##################################################

            cumulative = 0

            bus_factor = 0

            for count in sorted_counts:

                cumulative += count

                bus_factor += 1

                if (

                    cumulative
                    /
                    total_commits

                ) >= 0.5:

                    break

            ##################################################
            # Diversity index
            ##################################################

            probs = [

                c / total_commits

                for c in contribution_counter.values()

            ]

            diversity = 1.0 - sum(

                p * p

                for p in probs

            )

        ######################################################

        return {

            "total_contributors":
                total_contributors,

            "contributors_last_90d":
                len(recent),

            "bus_factor":
                bus_factor,

            "contributor_diversity_index":
                diversity,

        }