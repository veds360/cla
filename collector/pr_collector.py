from datetime import (
    datetime,
    timezone,
)


class PRCollector:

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

        pulls = context.get_pulls()

        now = datetime.now(
            timezone.utc,
        )

        ######################################################

        open_prs = 0

        merged_last_year = 0

        closed_last_year = 0

        stale_open = 0

        ######################################################

        for pr in pulls:

            ##################################################
            # Open PRs
            ##################################################

            if pr["state"] == "open":

                open_prs += 1

                updated = self._parse_time(
                    pr["updated_at"]
                )

                if (

                    now - updated

                ).days > 90:

                    stale_open += 1

            ##################################################
            # Closed PRs
            ##################################################

            else:
                if pr.get("closed_at") is None:
                    continue
                closed_time = self._parse_time(
                    pr["closed_at"]
                )
                

                if (

                    now - closed_time

                ).days <= 365:

                    closed_last_year += 1

                    if pr["merged_at"] is not None:

                        merged_last_year += 1

        ######################################################
        # Merge ratio
        ######################################################

        if closed_last_year == 0:

            merge_ratio = 0.0

        else:

            merge_ratio = (

                merged_last_year

                /

                closed_last_year

            )

        ######################################################
        # Stale ratio
        ######################################################

        if open_prs == 0:

            stale_ratio = 0.0

        else:

            stale_ratio = (

                stale_open

                /

                open_prs

            )

        ######################################################

        return {

            "open_prs":
                open_prs,

            "merge_ratio_last_365d":
                merge_ratio,

            "stale_pr_ratio":
                stale_ratio,

        }