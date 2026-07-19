from validator import SampleValidator


validator = SampleValidator()


sample = {

    "full_name": "pallets/flask",

    "owner": "pallets",

    "repo": "flask",

    "package": "flask",

    "label": 0,

    "file_extensions": [
        ".py",
        ".md",
    ],

    "metrics": {

        "maintenance": {
            "days_since_last_push": 37,
            "commits_last_30d": 0,
            "avg_commits_per_week_last_year": 1.5,
            "weeks_with_commit_last_90d": 4,
        },

        "releases": {
            "days_since_last_release": 149,
            "total_releases": 38,
            "releases_last_365d": 2,
            "avg_days_between_releases": 76.7,
        },

        "contributors": {
            "total_contributors": 400,
            "contributors_last_90d": 1,
            "bus_factor": 1,
            "contributor_diversity_index": 0.36,
        },

        "issues": {
            "open_issues": 3,
            "closed_issues": 151,
            "stale_issue_ratio": 0.0,
        },

        "prs": {
            "open_prs": 7,
            "merge_ratio_last_365d": 0.13,
            "stale_pr_ratio": 0.14,
        },

        "popularity": {
            "stars": 71962,
            "forks": 16905,
            "watchers": 71962,
            "subscribers_count": 2087,
            "repo_age_days": 5947,
            "stars_per_month": 368.3,
            "forks_per_month": 86.5,
        },

        "workflow": {
            "workflow_count": 5,
            "has_workflows": True,
            "has_pull_request_target": False,
            "has_write_all_permissions": False,
            "has_explicit_permissions": True,
            "has_secret_reference": False,
            "sha_pinned_action_ratio": 0.0,
        },

        "security_governance": {
            "has_security_md": False,
            "has_dependabot": False,
            "has_renovate": False,
            "has_dependabot_or_renovate": False,
        },

        "install_script": {
            "package_json_has_preinstall": False,
            "package_json_has_install": False,
            "package_json_has_postinstall": False,
            "package_json_has_prepare": False,
        },

    },

}


result = validator.validate(
    sample
)


print(result)