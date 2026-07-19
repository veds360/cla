# from torch_geometric.data import HeteroData
# import torch

# data = HeteroData()

# # ---------- Node feature lists ----------
# node_features = {
#     "repo": [],
#     "security": [],
#     "activity": [],
#     "community": [],
#     "popularity": [],
#     "package": [],
#     "user": [],
#     "filetype": [],
# }

# # ---------- Node mappings ----------
# package_map = {}
# user_map = {}
# filetype_map = {}

# # ---------- Edge lists ----------
# edges = {
#     ("repo", "has_security", "security"): [[], []],
#     ("repo", "has_activity", "activity"): [[], []],
#     ("repo", "has_community", "community"): [[], []],
#     ("repo", "has_popularity", "popularity"): [[], []],

#     ("repo", "uses_package", "package"): [[], []],
#     ("repo", "owned_by", "user"): [[], []],
#     ("repo", "contains", "filetype"): [[], []],
# }

# repo_labels = []





# for repo_idx, repo in enumerate(dataset):

#     metrics = repo["metrics"]

#     # ---------------- Repo node ----------------
#     repo_feat = [
#         1.0    # placeholder (later can replace by learnable embedding)
#     ]
#     node_features["repo"].append(repo_feat)

#     repo_labels.append(repo["label"])

#     # ---------------- Security ----------------
#     sec_feat = [
#         float(metrics["security_governance"]["has_security_md"]),
#         float(metrics["security_governance"]["has_dependabot"]),
#         float(metrics["security_governance"]["has_renovate"]),
#         float(metrics["install_script"]["package_json_has_preinstall"]),
#         float(metrics["install_script"]["package_json_has_postinstall"]),
#     ]

#     sec_idx = len(node_features["security"])
#     node_features["security"].append(sec_feat)

#     edges[("repo","has_security","security")][0].append(repo_idx)
#     edges[("repo","has_security","security")][1].append(sec_idx)

#     # ---------------- Activity ----------------
#     act_feat = [
#         metrics["maintenance"]["days_since_last_push"],
#         metrics["maintenance"]["commits_last_30d"],
#         metrics["releases"]["days_since_last_release"],
#         metrics["workflow"]["workflow_count"],
#     ]

#     act_idx = len(node_features["activity"])
#     node_features["activity"].append(act_feat)

#     edges[("repo","has_activity","activity")][0].append(repo_idx)
#     edges[("repo","has_activity","activity")][1].append(act_idx)

#     # ---------------- Community ----------------
#     comm_feat = [
#         metrics["contributors"]["total_contributors"],
#         metrics["contributors"]["bus_factor"],
#         metrics["issues"]["open_issues"],
#         metrics["prs"]["open_prs"],
#     ]

#     comm_idx = len(node_features["community"])
#     node_features["community"].append(comm_feat)

#     edges[("repo","has_community","community")][0].append(repo_idx)
#     edges[("repo","has_community","community")][1].append(comm_idx)

#     # ---------------- Popularity ----------------
#     pop_feat = [
#         metrics["popularity"]["stars"],
#         metrics["popularity"]["forks"],
#         metrics["popularity"]["watchers"],
#         metrics["popularity"]["repo_age_days"],
#     ]

#     pop_idx = len(node_features["popularity"])
#     node_features["popularity"].append(pop_feat)

#     edges[("repo","has_popularity","popularity")][0].append(repo_idx)
#     edges[("repo","has_popularity","popularity")][1].append(pop_idx)

#     # ---------------- Package (shared) ----------------
#     pkg = repo["package"]

#     if pkg not in package_map:
#         package_map[pkg] = len(node_features["package"])
#         node_features["package"].append([1.0])

#     edges[("repo","uses_package","package")][0].append(repo_idx)
#     edges[("repo","uses_package","package")][1].append(package_map[pkg])

#     # ---------------- Owner/User (shared) ----------------
#     owner = repo["owner"]

#     if owner not in user_map:
#         user_map[owner] = len(node_features["user"])
#         node_features["user"].append([1.0])

#     edges[("repo","owned_by","user")][0].append(repo_idx)
#     edges[("repo","owned_by","user")][1].append(user_map[owner])

#     # ---------------- File types ----------------
#     # Example:
#     # repo["file_extensions"] = [".js",".json",".ts"]

#     for ext in repo.get("file_extensions", []):

#         if ext not in filetype_map:
#             filetype_map[ext] = len(node_features["filetype"])
#             node_features["filetype"].append([1.0])

#         edges[("repo","contains","filetype")][0].append(repo_idx)
#         edges[("repo","contains","filetype")][1].append(filetype_map[ext])




# for node_type in node_features:
#     data[node_type].x = torch.tensor(
#         node_features[node_type],
#         dtype=torch.float
#     )

# for edge_type, edge_index in edges.items():
#     data[edge_type].edge_index = torch.tensor(
#         edge_index,
#         dtype=torch.long
#     )

# data["repo"].y = torch.tensor(repo_labels)