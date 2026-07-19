from datetime import (
    datetime,
    timezone,
)


class ReleaseCollector:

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

        releases = context.get_releases()

        now = datetime.now(
            timezone.utc,
        )

        ######################################################
        # No releases
        ######################################################

        if len(releases) == 0:

            return {

                "days_since_last_release": 99999,

                "total_releases": 0,

                "releases_last_365d": 0,

                "avg_days_between_releases": 99999,

            }

        ######################################################
        # Parse release dates
        ######################################################

        dates = []

        for release in releases:

            timestamp = (

                release.get("published_at")

                or

                release.get("created_at")

            )

            if timestamp is None:

                continue

            # dates.append(
            #     self._parse_time(
            #         timestamp
            #     )
            # )
            try:

                dates.append(
                    self._parse_time(timestamp)
                )

            except Exception:

                continue

        ######################################################

        if len(dates) == 0:

            return {

                "days_since_last_release": 99999,

                "total_releases": 0,

                "releases_last_365d": 0,

                "avg_days_between_releases": 99999,

            }

        ######################################################

        dates.sort()

        ######################################################
        # Latest release
        ######################################################

        latest = dates[-1]

        days_since_last_release = (

            now - latest

        ).days

        ######################################################
        # Releases in last year
        ######################################################

        releases_last_year = 0

        for date in dates:

            if (now - date).days <= 365:

                releases_last_year += 1

        ######################################################
        # Average interval
        ######################################################

        if len(dates) < 2:

            avg_gap = 99999

        else:

            gaps = []

            for i in range(

                1,

                len(dates),

            ):

                gap = (

                    dates[i]

                    -

                    dates[i - 1]

                ).days

                gaps.append(
                    gap
                )

            avg_gap = (

                sum(gaps)

                /

                len(gaps)

            )

        ######################################################

        return {

            "days_since_last_release":
                days_since_last_release,

            "total_releases":
                len(dates),

            "releases_last_365d":
                releases_last_year,

            "avg_days_between_releases":
                avg_gap,

        }