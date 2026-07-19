from datetime import (
    datetime,
    timedelta,
    timezone,
)


class MaintenanceCollector:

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

    @staticmethod
    def _is_merge_commit(commit):

        message = (
            commit.get("commit", {})
            .get("message", "")
        )

        return message.startswith(
            "Merge "
        )

    ##########################################################

    def collect(
        self,
        context,
    ):

        repo = context.repo_data

        commits = context.get_commits()

        now = datetime.now(
            timezone.utc,
        )

        ######################################################
        # Repository dates
        ######################################################

        created_at = self._parse_time(
            repo["created_at"]
        )

        pushed_at = self._parse_time(
            repo["pushed_at"]
        )

        ######################################################
        # Metric 1
        ######################################################

        days_since_last_push = (
            now - pushed_at
        ).days

        ######################################################
        # Metric 2/3/4
        ######################################################

        commits_last_30d = 0

        commits_last_year = 0

        active_weeks = set()

        for commit in commits:

            ##################################################

            if self._is_merge_commit(
                commit
            ):

                continue

            ##################################################

            commit_time = self._parse_time(

                commit["commit"][
                    "committer"
                ]["date"]

            )

            ##################################################

            age_days = (
                now - commit_time
            ).days

            ##################################################
            # Last 30 days
            ##################################################

            if age_days <= 30:

                commits_last_30d += 1

            ##################################################
            # Last year
            ##################################################

            if age_days <= 365:

                commits_last_year += 1

            ##################################################
            # Active weeks
            ##################################################

            if age_days <= 90:

                year, week, _ = (
                    commit_time.isocalendar()
                )

                active_weeks.add(
                    (
                        year,
                        week,
                    )
                )

        ######################################################
        # Repository age
        ######################################################

        repo_age_days = max(
            (
                now - created_at
            ).days,
            1,
        )

        weeks_alive = min(

            repo_age_days / 7,

            52,

        )

        avg_commits_per_week_last_year = (

            commits_last_year
            /
            max(
                weeks_alive,
                1,
            )

        )

        ######################################################

        return {

            "days_since_last_push":
                days_since_last_push,

            "commits_last_30d":
                commits_last_30d,

            "avg_commits_per_week_last_year":
                avg_commits_per_week_last_year,

            "weeks_with_commit_last_90d":
                len(active_weeks),

        }