# feature_extractor.py

# def extract_security(metrics):
#     sg = metrics["security_governance"]
#     ins = metrics["install_script"]
#     wf = metrics["workflow"]

#     return [
#         float(sg["has_security_md"]),
#         float(sg["has_dependabot"]),
#         float(sg["has_renovate"]),
#         float(sg["has_dependabot_or_renovate"]),

#         float(ins["package_json_has_preinstall"]),
#         float(ins["package_json_has_install"]),
#         float(ins["package_json_has_postinstall"]),
#         float(ins["package_json_has_prepare"]),

#         float(wf["has_pull_request_target"]),
#         float(wf["has_write_all_permissions"]),
#         float(wf["has_explicit_permissions"]),
#         float(wf["has_secret_reference"]),
#         float(wf["sha_pinned_action_ratio"]),
#     ]

def extract_security(metrics):

    sg = metrics["security_governance"]

    ins = metrics["install_script"]

    wf = metrics["workflow"]

    return [

        float(
            sg["has_security_md"]
        ),

        float(
            sg["has_dependabot"]
        ),

        float(
            sg["has_renovate"]
        ),

        float(
            sg["has_dependabot_or_renovate"]
        ),

        float(
            ins["has_install_execution"]
        ),

        float(
            ins["has_build_execution"]
        ),

        float(
            ins["has_lifecycle_script"]
        ),

        float(
            wf["has_pull_request_target"]
        ),

        float(
            wf["has_write_all_permissions"]
        ),

        float(
            wf["has_explicit_permissions"]
        ),

        float(
            wf["has_secret_reference"]
        ),

        float(
            wf["sha_pinned_action_ratio"]
        ),

    ]


def extract_activity(metrics):
    m = metrics["maintenance"]
    r = metrics["releases"]
    w = metrics["workflow"]

    return [
        m["days_since_last_push"],
        m["commits_last_30d"],
        m["avg_commits_per_week_last_year"],
        m["weeks_with_commit_last_90d"],

        r["days_since_last_release"],
        r["total_releases"],
        r["releases_last_365d"],
        r["avg_days_between_releases"],

        w["workflow_count"],
        float(w["has_workflows"]),
    ]


def extract_community(metrics):
    c = metrics["contributors"]
    i = metrics["issues"]
    p = metrics["prs"]

    return [
        c["total_contributors"],
        c["contributors_last_90d"],
        c["bus_factor"],
        c["contributor_diversity_index"],

        i["open_issues"],
        i["closed_issues"],
        i["stale_issue_ratio"],

        p["open_prs"],
        p["merge_ratio_last_365d"],
        p["stale_pr_ratio"],
    ]


def extract_popularity(metrics):
    p = metrics["popularity"]

    return [
        p["stars"],
        p["forks"],
        p["watchers"],
        p["subscribers_count"],
        p["repo_age_days"],
        p["stars_per_month"],
        p["forks_per_month"],
    ]