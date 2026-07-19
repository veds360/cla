
# validator.py

import math


class ValidationError:
    pass


class SampleValidator:

    ##########################################################
    # Required top-level fields
    ##########################################################

    REQUIRED_TOP_LEVEL = {

        "full_name",

        "owner",

        "repo",

        "package",

        "label",

        "file_extensions",

        "metrics",

    }

    ##########################################################
    # Required metric sections
    ##########################################################

    REQUIRED_METRIC_SECTIONS = {

        "maintenance",

        "releases",

        "contributors",

        "issues",

        "prs",

        "popularity",

        "workflow",

        "security_governance",

    }

    ##########################################################
    # Fields that must be ratios [0, 1]
    ##########################################################

    RATIO_FIELDS = {

        (
            "issues",
            "stale_issue_ratio",
        ),

        (
            "prs",
            "merge_ratio_last_365d",
        ),

        (
            "prs",
            "stale_pr_ratio",
        ),

        (
            "workflow",
            "sha_pinned_action_ratio",
        ),

        (
            "contributors",
            "contributor_diversity_index",
        ),

    }

    ##########################################################
    # Fields that must be numeric and non-negative
    ##########################################################

    NON_NEGATIVE_FIELDS = {

        (
            "maintenance",
            "days_since_last_push",
        ),

        (
            "maintenance",
            "commits_last_30d",
        ),

        (
            "maintenance",
            "avg_commits_per_week_last_year",
        ),

        (
            "maintenance",
            "weeks_with_commit_last_90d",
        ),

        (
            "releases",
            "days_since_last_release",
        ),

        (
            "releases",
            "total_releases",
        ),

        (
            "releases",
            "releases_last_365d",
        ),

        (
            "releases",
            "avg_days_between_releases",
        ),

        (
            "contributors",
            "total_contributors",
        ),

        (
            "contributors",
            "contributors_last_90d",
        ),

        (
            "contributors",
            "bus_factor",
        ),

        (
            "issues",
            "open_issues",
        ),

        (
            "issues",
            "closed_issues",
        ),

        (
            "prs",
            "open_prs",
        ),

        (
            "popularity",
            "stars",
        ),

        (
            "popularity",
            "forks",
        ),

        (
            "popularity",
            "watchers",
        ),

        (
            "popularity",
            "subscribers_count",
        ),

        (
            "popularity",
            "repo_age_days",
        ),

        (
            "popularity",
            "stars_per_month",
        ),

        (
            "popularity",
            "forks_per_month",
        ),

        (
            "workflow",
            "workflow_count",
        ),

    }

    ##########################################################
    # Boolean fields
    ##########################################################

    BOOLEAN_FIELDS = {

        (
            "workflow",
            "has_workflows",
        ),

        (
            "workflow",
            "has_pull_request_target",
        ),

        (
            "workflow",
            "has_write_all_permissions",
        ),

        (
            "workflow",
            "has_explicit_permissions",
        ),

        (
            "workflow",
            "has_secret_reference",
        ),

        (
            "security_governance",
            "has_security_md",
        ),

        (
            "security_governance",
            "has_dependabot",
        ),

        (
            "security_governance",
            "has_renovate",
        ),

        (
            "security_governance",
            "has_dependabot_or_renovate",
        ),

    }

    ##########################################################
    # Validation helpers
    ##########################################################

    @staticmethod
    def _is_missing(value):

        return (

            value is None

            or

            (
                isinstance(
                    value,
                    str,
                )

                and

                value.strip() == ""

            )

        )

    ##########################################################

    @staticmethod
    def _is_finite_number(value):

        return (

            isinstance(
                value,
                (int, float),
            )

            and

            not isinstance(
                value,
                bool,
            )

            and

            math.isfinite(
                value
            )

        )

    ##########################################################

    def _validate_no_missing_values(
        self,
        value,
        path,
        errors,
    ):

        ######################################################
        # None / empty strings
        ######################################################

        if self._is_missing(
            value
        ):

            errors.append(

                f"Missing value: {path}"

            )

            return

        ######################################################
        # Dictionary
        ######################################################

        if isinstance(
            value,
            dict,
        ):

            if len(value) == 0:

                errors.append(

                    f"Empty dictionary: {path}"

                )

                return

            for key, child in value.items():

                self._validate_no_missing_values(

                    child,

                    f"{path}.{key}",

                    errors,

                )

        ######################################################
        # List
        ######################################################

        elif isinstance(
            value,
            list,
        ):

            for index, child in enumerate(
                value
            ):

                self._validate_no_missing_values(

                    child,

                    f"{path}[{index}]",

                    errors,

                )

    ##########################################################

    def _validate_types(
        self,
        sample,
        errors,
    ):

        ######################################################
        # Top-level fields
        ######################################################

        if not isinstance(
            sample.get("full_name"),
            str,
        ):

            errors.append(
                "full_name must be string"
            )

        if not isinstance(
            sample.get("owner"),
            str,
        ):

            errors.append(
                "owner must be string"
            )

        if not isinstance(
            sample.get("repo"),
            str,
        ):

            errors.append(
                "repo must be string"
            )

        if not isinstance(
            sample.get("package"),
            str,
        ):

            errors.append(
                "package must be string"
            )

        ######################################################
        # Label
        ######################################################

        label = sample.get(
            "label"
        )

        if (

            not isinstance(
                label,
                int,
            )

            or

            isinstance(
                label,
                bool,
            )

        ):

            errors.append(
                "label must be integer"
            )

        ######################################################
        # File extensions
        ######################################################

        extensions = sample.get(
            "file_extensions"
        )

        if not isinstance(
            extensions,
            list,
        ):

            errors.append(
                "file_extensions must be list"
            )

        else:

            for index, ext in enumerate(
                extensions
            ):

                if not isinstance(
                    ext,
                    str,
                ):

                    errors.append(

                        f"file_extensions[{index}] "
                        "must be string"

                    )

    ##########################################################

    def _validate_metrics(
        self,
        metrics,
        errors,
    ):

        ######################################################
        # Ratio fields
        ######################################################

        for section, field in self.RATIO_FIELDS:

            if section not in metrics:

                continue

            if field not in metrics[section]:

                errors.append(

                    f"Missing metric field: "
                    f"{section}.{field}"

                )

                continue

            value = metrics[
                section
            ][
                field
            ]

            if not self._is_finite_number(
                value
            ):

                errors.append(

                    f"{section}.{field} "
                    "must be finite number"

                )

                continue

            if not (
                0.0 <= value <= 1.0
            ):

                errors.append(

                    f"{section}.{field} "
                    "must be between 0 and 1"

                )

        ######################################################
        # Non-negative fields
        ######################################################

        for section, field in self.NON_NEGATIVE_FIELDS:

            if section not in metrics:

                continue

            if field not in metrics[section]:

                errors.append(

                    f"Missing metric field: "
                    f"{section}.{field}"

                )

                continue

            value = metrics[
                section
            ][
                field
            ]

            if not self._is_finite_number(
                value
            ):

                errors.append(

                    f"{section}.{field} "
                    "must be finite number"

                )

                continue

            if value < 0:

                errors.append(

                    f"{section}.{field} "
                    "cannot be negative"

                )

        ######################################################
        # Boolean fields
        ######################################################

        for section, field in self.BOOLEAN_FIELDS:

            if section not in metrics:

                continue

            if field not in metrics[section]:

                errors.append(

                    f"Missing metric field: "
                    f"{section}.{field}"

                )

                continue

            value = metrics[
                section
            ][
                field
            ]

            if not isinstance(
                value,
                bool,
            ):

                errors.append(

                    f"{section}.{field} "
                    "must be boolean"

                )

    ##########################################################

    def validate(
        self,
        sample,
    ):

        errors = []

        ######################################################
        # Sample itself
        ######################################################

        if not isinstance(
            sample,
            dict,
        ):

            return {

                "valid": False,

                "errors": [
                    "Sample must be dictionary"
                ],

            }

        ######################################################
        # Required top-level fields
        ######################################################

        for field in self.REQUIRED_TOP_LEVEL:

            if field not in sample:

                errors.append(

                    f"Missing top-level field: "
                    f"{field}"

                )

        if errors:

            return {

                "valid": False,

                "errors": errors,

            }

        ######################################################
        # Check None / empty values recursively
        ######################################################

        self._validate_no_missing_values(

            sample,

            "sample",

            errors,

        )

        ######################################################
        # Metrics
        ######################################################

        metrics = sample.get(
            "metrics"
        )

        if not isinstance(
            metrics,
            dict,
        ):

            errors.append(
                "metrics must be dictionary"
            )

        else:

            ##################################################
            # Required metric sections
            ##################################################

            for section in (
                self.REQUIRED_METRIC_SECTIONS
            ):

                if section not in metrics:

                    errors.append(

                        f"Missing metric section: "
                        f"{section}"

                    )

            ##################################################
            # Validate metric fields
            ##################################################

            if all(

                section in metrics

                for section
                in self.REQUIRED_METRIC_SECTIONS

            ):

                self._validate_metrics(

                    metrics,

                    errors,

                )

        ######################################################
        # Type validation
        ######################################################

        self._validate_types(

            sample,

            errors,

        )

        ######################################################
        # Result
        ######################################################

        return {

            "valid":
                len(errors) == 0,

            "errors":
                errors,

        }
