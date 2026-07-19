from datetime import (
    datetime,
    timezone,
)


class IssueCollector:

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

        issues = context.get_issues()

        now = datetime.now(
            timezone.utc,
        )

        ######################################################
        # Remove pull requests
        ######################################################

        issues = [

            issue

            for issue in issues

            if "pull_request" not in issue

        ]

        ######################################################

        open_issues = 0

        closed_issues = 0

        stale_open = 0

        ######################################################

        for issue in issues:

            if issue["state"] == "open":

                open_issues += 1

                # updated = self._parse_time(
                #     issue["updated_at"]
                # )
                try:

                    updated = self._parse_time(
                        issue["updated_at"]
                    )

                except Exception:

                    continue

                if (

                    now - updated

                ).days > 90:

                    stale_open += 1

            else:

                closed_issues += 1

        ######################################################

        if open_issues == 0:

            stale_ratio = 0.0

        else:

            stale_ratio = (

                stale_open
                /
                open_issues

            )

        ######################################################

        return {

            "open_issues":
                open_issues,

            "closed_issues":
                closed_issues,

            "stale_issue_ratio":
                stale_ratio,

        }