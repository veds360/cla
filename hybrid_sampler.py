# # hybrid_sampler.py

# import random
# from collections import defaultdict

# import torch
# from torch_geometric.data import HeteroData


# class CLAHGHybridSampler:

#     """
#     Hybrid heterogeneous subgraph sampler inspired by CLA-HG.

#     Meta-paths:
#         1. Repo -> Package -> Repo
#         2. Repo -> User -> Repo
#         3. Repo -> Filetype -> Repo

#     Sampling:
#         Hop 1: maximum 10 neighbors
#         Hop 2: maximum 5 neighbors

#     Strategy:
#         1. Meta-path-guided Random Walk with Restart
#         2. Prefer meta-path-guided neighbors
#         3. If insufficient, fill using ordinary graph neighbors
#         4. Preserve heterogeneous graph structure
#     """

#     def __init__(
#         self,
#         data,
#         first_hop=10,
#         second_hop=5,
#         restart_prob=0.5,
#         walk_length=10,
#         walks_per_root=5,
#         seed=42,
#     ):

#         self.data = data

#         self.first_hop = first_hop
#         self.second_hop = second_hop

#         self.restart_prob = restart_prob

#         self.walk_length = walk_length
#         self.walks_per_root = walks_per_root

#         self.random = random.Random(seed)

#         # --------------------------------------------------
#         # Meta-path definitions
#         # --------------------------------------------------

#         self.meta_paths = [

#             (
#                 ("repo", "uses_package", "package"),
#                 ("package", "used_by", "repo"),
#             ),

#             (
#                 ("repo", "owned_by", "user"),
#                 ("user", "owns", "repo"),
#             ),

#             (
#                 ("repo", "contains", "filetype"),
#                 ("filetype", "present_in", "repo"),
#             ),
#         ]

#         # --------------------------------------------------
#         # Build adjacency lookup structures
#         # --------------------------------------------------

#         self.adjacency = self._build_adjacency()

#         # --------------------------------------------------
#         # Build meta-path transitions
#         # --------------------------------------------------

#         self.meta_path_neighbors = (
#             self._build_meta_path_neighbors()
#         )

#     # ======================================================
#     # Build adjacency
#     # ======================================================

#     def _build_adjacency(self):

#         adjacency = defaultdict(
#             lambda: defaultdict(list)
#         )

#         for edge_type in self.data.edge_types:

#             src_type, relation, dst_type = edge_type

#             edge_index = self.data[
#                 edge_type
#             ].edge_index

#             src_nodes = edge_index[0].tolist()
#             dst_nodes = edge_index[1].tolist()

#             for src, dst in zip(
#                 src_nodes,
#                 dst_nodes,
#             ):

#                 adjacency[
#                     src_type,
#                     src
#                 ][
#                     dst_type,
#                     relation
#                 ].append(dst)

#         return adjacency

#     # ======================================================
#     # Build meta-path Repo -> Repo neighbors
#     # ======================================================

#     def _build_meta_path_neighbors(self):

#         meta_neighbors = defaultdict(
#             lambda: defaultdict(set)
#         )

#         for meta_path_id, meta_path in enumerate(
#             self.meta_paths
#         ):

#             first_edge = meta_path[0]
#             second_edge = meta_path[1]

#             first_src_type = first_edge[0]
#             first_relation = first_edge[1]
#             first_dst_type = first_edge[2]

#             second_relation = second_edge[1]
#             second_dst_type = second_edge[2]

#             if first_src_type != "repo":
#                 continue

#             if second_dst_type != "repo":
#                 continue

#             first_edges = self.data[
#                 first_edge
#             ].edge_index

#             second_edges = self.data[
#                 second_edge
#             ].edge_index

#             # --------------------------------------------------
#             # Build intermediate -> repo lookup
#             # --------------------------------------------------

#             intermediate_to_repos = defaultdict(
#                 list
#             )

#             for intermediate, repo in zip(
#                 second_edges[0].tolist(),
#                 second_edges[1].tolist(),
#             ):

#                 intermediate_to_repos[
#                     intermediate
#                 ].append(repo)

#             # --------------------------------------------------
#             # Repo -> intermediate -> Repo
#             # --------------------------------------------------

#             for repo, intermediate in zip(
#                 first_edges[0].tolist(),
#                 first_edges[1].tolist(),
#             ):

#                 connected_repos = (
#                     intermediate_to_repos[
#                         intermediate
#                     ]
#                 )

#                 for other_repo in connected_repos:

#                     # Don't include the root itself
#                     if other_repo == repo:
#                         continue

#                     meta_neighbors[
#                         meta_path_id
#                     ][repo].add(
#                         other_repo
#                     )

#         return meta_neighbors

#     # ======================================================
#     # Meta-path guided Random Walk with Restart
#     # ======================================================

#     def meta_path_random_walk(
#         self,
#         root_repo,
#         meta_path_id,
#     ):

#         """
#         Performs Random Walk with Restart over the
#         repository-level graph induced by one meta-path.

#         Returns nodes visited by the walk.
#         """

#         visited = set()

#         neighbors_dict = (
#             self.meta_path_neighbors[
#                 meta_path_id
#             ]
#         )

#         if root_repo not in neighbors_dict:

#             return visited

#         for _ in range(
#             self.walks_per_root
#         ):

#             current = root_repo

#             for _ in range(
#                 self.walk_length
#             ):

#                 # Restart
#                 if (
#                     self.random.random()
#                     < self.restart_prob
#                 ):

#                     current = root_repo

#                 neighbors = list(
#                     neighbors_dict.get(
#                         current,
#                         []
#                     )
#                 )

#                 if len(neighbors) == 0:

#                     current = root_repo

#                     continue

#                 next_node = (
#                     self.random.choice(
#                         neighbors
#                     )
#                 )

#                 if next_node != root_repo:

#                     visited.add(
#                         next_node
#                     )

#                 current = next_node

#         return visited

#     # ======================================================
#     # Get meta-path guided neighbors
#     # ======================================================

#     def get_meta_path_neighbors(
#         self,
#         root_repo,
#     ):

#         """
#         Combines the results of RWR over all
#         three meta-paths.
#         """

#         neighbors = set()

#         for meta_path_id in range(
#             len(self.meta_paths)
#         ):

#             visited = (
#                 self.meta_path_random_walk(
#                     root_repo,
#                     meta_path_id,
#                 )
#             )

#             neighbors.update(
#                 visited
#             )

#         return neighbors

#     # ======================================================
#     # Get ordinary heterogeneous neighbors
#     # ======================================================

#     def get_direct_neighbors(
#         self,
#         node_type,
#         node_id,
#     ):

#         """
#         Returns all directly connected nodes
#         from a given node.
#         """

#         neighbors = []

#         node_key = (
#             node_type,
#             node_id
#         )

#         if node_key not in self.adjacency:

#             return neighbors

#         for (
#             dst_type,
#             relation
#         ), dst_nodes in self.adjacency[
#             node_key
#         ].items():

#             for dst in dst_nodes:

#                 neighbors.append(
#                     (
#                         dst_type,
#                         dst,
#                     )
#                 )

#         return neighbors

#     # ======================================================
#     # Hybrid sample first-hop repositories
#     # ======================================================

#     def sample_first_hop(
#         self,
#         root_repo,
#     ):

#         # --------------------------------------------------
#         # Step 1: Meta-path guided neighbors
#         # --------------------------------------------------

#         meta_neighbors = list(
#             self.get_meta_path_neighbors(
#                 root_repo
#             )
#         )

#         self.random.shuffle(
#             meta_neighbors
#         )

#         selected = []

#         # First prioritize meta-path neighbors

#         selected.extend(
#             meta_neighbors[
#                 :self.first_hop
#             ]
#         )

#         # --------------------------------------------------
#         # Step 2: Fill remaining slots using
#         # ordinary Repo neighbors
#         # --------------------------------------------------

#         if len(selected) < self.first_hop:

#             direct_repo_neighbors = []

#             for (
#                 dst_type,
#                 dst
#             ) in self.get_direct_neighbors(
#                 "repo",
#                 root_repo,
#             ):

#                 if dst_type == "repo":

#                     direct_repo_neighbors.append(
#                         dst
#                     )

#             # Remove duplicates
#             direct_repo_neighbors = list(
#                 set(
#                     direct_repo_neighbors
#                 )
#             )

#             self.random.shuffle(
#                 direct_repo_neighbors
#             )

#             for repo in (
#                 direct_repo_neighbors
#             ):

#                 if repo == root_repo:

#                     continue

#                 if repo not in selected:

#                     selected.append(
#                         repo
#                     )

#                 if (
#                     len(selected)
#                     >= self.first_hop
#                 ):

#                     break

#         return selected[
#             :self.first_hop
#         ]

#     # ======================================================
#     # Sample second-hop repositories
#     # ======================================================

#     def sample_second_hop(
#         self,
#         first_hop_repo,
#         already_selected,
#     ):

#         # --------------------------------------------------
#         # Meta-path neighbors first
#         # --------------------------------------------------

#         meta_neighbors = list(
#             self.get_meta_path_neighbors(
#                 first_hop_repo
#             )
#         )

#         self.random.shuffle(
#             meta_neighbors
#         )

#         selected = []

#         for repo in meta_neighbors:

#             if repo in already_selected:

#                 continue

#             selected.append(
#                 repo
#             )

#             if (
#                 len(selected)
#                 >= self.second_hop
#             ):

#                 break

#         # --------------------------------------------------
#         # Fill remaining slots using direct
#         # repository neighbors
#         # --------------------------------------------------

#         if len(selected) < self.second_hop:

#             direct_repo_neighbors = []

#             for (
#                 dst_type,
#                 dst
#             ) in self.get_direct_neighbors(
#                 "repo",
#                 first_hop_repo,
#             ):

#                 if dst_type == "repo":

#                     direct_repo_neighbors.append(
#                         dst
#                     )

#             self.random.shuffle(
#                 direct_repo_neighbors
#             )

#             for repo in (
#                 direct_repo_neighbors
#             ):

#                 if repo in already_selected:

#                     continue

#                 if repo in selected:

#                     continue

#                 selected.append(
#                     repo
#                 )

#                 if (
#                     len(selected)
#                     >= self.second_hop
#                 ):

#                     break

#         return selected[
#             :self.second_hop
#         ]

#     # ======================================================
#     # Collect repository nodes
#     # ======================================================

#     def collect_repository_nodes(
#         self,
#         root_repo,
#     ):

#         sampled_repos = {
#             root_repo
#         }

#         # --------------------------------------------------
#         # Hop 1
#         # --------------------------------------------------

#         hop1 = self.sample_first_hop(
#             root_repo
#         )

#         sampled_repos.update(
#             hop1
#         )

#         # --------------------------------------------------
#         # Hop 2
#         # --------------------------------------------------

#         for repo in hop1:

#             hop2 = self.sample_second_hop(
#                 repo,
#                 sampled_repos,
#             )

#             sampled_repos.update(
#                 hop2
#             )

#         return sampled_repos

#     # ======================================================
#     # Add associated nodes
#     # ======================================================

#     def collect_all_nodes(
#         self,
#         repository_nodes,
#     ):

#         nodes = defaultdict(
#             set
#         )

#         # Always include repositories

#         nodes[
#             "repo"
#         ].update(
#             repository_nodes
#         )

#         # --------------------------------------------------
#         # Include all nodes directly connected
#         # to sampled repositories
#         # --------------------------------------------------

#         for repo in repository_nodes:

#             for (
#                 dst_type,
#                 dst
#             ) in self.get_direct_neighbors(
#                 "repo",
#                 repo,
#             ):

#                 # Include only associated
#                 # heterogeneous nodes

#                 if dst_type in [
#                     "package",
#                     "user",
#                     "filetype",
#                     "security",
#                     "activity",
#                     "community",
#                     "popularity",
#                 ]:

#                     nodes[
#                         dst_type
#                     ].add(
#                         dst
#                     )

#         return nodes

#     # ======================================================
#     # Build sampled HeteroData
#     # ======================================================

#     def build_subgraph(
#         self,
#         root_repos,
#     ):

#         # --------------------------------------------------
#         # Collect repository neighborhood
#         # --------------------------------------------------

#         repository_nodes = set()

#         for root_repo in root_repos:

#             repository_nodes.update(
#                 self.collect_repository_nodes(
#                     root_repo
#                 )
#             )

#         # --------------------------------------------------
#         # Collect heterogeneous nodes
#         # --------------------------------------------------

#         sampled_nodes = (
#             self.collect_all_nodes(
#                 repository_nodes
#             )
#         )

#         # --------------------------------------------------
#         # Create mapping from original IDs
#         # to local sampled IDs
#         # --------------------------------------------------

#         local_mapping = {}

#         for node_type, node_ids in (
#             sampled_nodes.items()
#         ):

#             sorted_ids = sorted(
#                 node_ids
#             )

#             local_mapping[
#                 node_type
#             ] = {
#                 old_id: new_id
#                 for new_id, old_id
#                 in enumerate(
#                     sorted_ids
#                 )
#             }

#         # --------------------------------------------------
#         # Create sampled graph
#         # --------------------------------------------------

#         subgraph = HeteroData()

#         # --------------------------------------------------
#         # Add node features
#         # --------------------------------------------------

#         for node_type, mapping in (
#             local_mapping.items()
#         ):

#             original_ids = list(
#                 mapping.keys()
#             )

#             if len(original_ids) == 0:

#                 continue

#             original_ids_tensor = (
#                 torch.tensor(
#                     original_ids,
#                     dtype=torch.long,
#                 )
#             )

#             subgraph[
#                 node_type
#             ].x = self.data[
#                 node_type
#             ].x[
#                 original_ids_tensor
#             ]

#             # Store original IDs

#             subgraph[
#                 node_type
#             ].original_ids = (
#                 original_ids_tensor
#             )

#         # --------------------------------------------------
#         # Add edges
#         # --------------------------------------------------

#         for edge_type in (
#             self.data.edge_types
#         ):

#             src_type, relation, dst_type = (
#                 edge_type
#             )

#             if (
#                 src_type
#                 not in local_mapping
#             ):

#                 continue

#             if (
#                 dst_type
#                 not in local_mapping
#             ):

#                 continue

#             original_edge_index = (
#                 self.data[
#                     edge_type
#                 ].edge_index
#             )

#             new_src = []
#             new_dst = []

#             src_mapping = (
#                 local_mapping[
#                     src_type
#                 ]
#             )

#             dst_mapping = (
#                 local_mapping[
#                     dst_type
#                 ]
#             )

#             for src, dst in zip(
#                 original_edge_index[
#                     0
#                 ].tolist(),

#                 original_edge_index[
#                     1
#                 ].tolist(),
#             ):

#                 if (
#                     src in src_mapping
#                     and dst in dst_mapping
#                 ):

#                     new_src.append(
#                         src_mapping[
#                             src
#                         ]
#                     )

#                     new_dst.append(
#                         dst_mapping[
#                             dst
#                         ]
#                     )

#             if len(new_src) == 0:

#                 continue

#             subgraph[
#                 edge_type
#             ].edge_index = torch.tensor(

#                 [
#                     new_src,
#                     new_dst,
#                 ],

#                 dtype=torch.long,
#             )

#         # --------------------------------------------------
#         # Root repository IDs
#         # --------------------------------------------------

#         subgraph.root_repos = torch.tensor(

#             [
#                 local_mapping[
#                     "repo"
#                 ][repo]

#                 for repo in root_repos

#                 if repo
#                 in local_mapping[
#                     "repo"
#                 ]
#             ],

#             dtype=torch.long,
#         )

#         return subgraph

#     # ======================================================
#     # Batch sampling
#     # ======================================================

#     def sample_batch(
#         self,
#         root_repos,
#     ):

#         """
#         root_repos:
#             List or tensor of repository IDs.

#         Returns:
#             Heterogeneous sampled subgraph.
#         """

#         if torch.is_tensor(
#             root_repos
#         ):

#             root_repos = (
#                 root_repos.tolist()
#             )

#         return self.build_subgraph(
#             root_repos
#         )


# # ==========================================================
# # Example Usage
# # ==========================================================

# if __name__ == "__main__":

#     # ------------------------------------------------------
#     # Load graph
#     # ------------------------------------------------------

#     data = torch.load(
#         "graph.pt",
#         map_location="cpu",
#         weights_only=False,
#     )

#     # ------------------------------------------------------
#     # Create sampler
#     # ------------------------------------------------------

#     sampler = CLAHGHybridSampler(

#         data,

#         first_hop=10,

#         second_hop=5,

#         restart_prob=0.5,

#         walk_length=10,

#         walks_per_root=5,

#         seed=42,
#     )

#     # ------------------------------------------------------
#     # Example batch of root repositories
#     # ------------------------------------------------------

#     root_repos = [
#         0,
#         1,
#         2,
#         3,
#     ]

#     # ------------------------------------------------------
#     # Sample heterogeneous subgraph
#     # ------------------------------------------------------

#     subgraph = sampler.sample_batch(
#         root_repos
#     )

#     # ------------------------------------------------------
#     # Print result
#     # ------------------------------------------------------

#     print(
#         "\nSampled Subgraph"
#     )

#     print(
#         "========================"
#     )

#     print(
#         "Root repositories:",
#         subgraph.root_repos.tolist()
#     )

#     print(
#         "\nNode Types:"
#     )

#     for node_type in (
#         subgraph.node_types
#     ):

#         print(

#             f"{node_type:12s} -> "

#             f"{subgraph[node_type].x.shape}"
#         )

#     print(
#         "\nEdge Types:"
#     )

#     for edge_type in (
#         subgraph.edge_types
#     ):

#         print(

#             f"{edge_type} -> "

#             f"{subgraph[edge_type].edge_index.shape[1]} edges"
#         )



# hybrid_sampler.py

import random
from collections import defaultdict

import torch
from torch_geometric.data import HeteroData


class CLAHGHybridSampler:

    """
    CLA-HG-inspired hybrid heterogeneous subgraph sampler.

    Meta-paths:

        P1:
            Repo -> Package -> Repo

        P2:
            Repo -> User -> Repo

        P3:
            Repo -> Filetype -> Repo

    Sampling strategy:

        1. Start from root repositories.

        2. Generate meta-path-guided repository candidates.

        3. For each root repository:
              - Prefer meta-path-guided candidates.
              - If fewer than first_hop are available,
                fill remaining slots using ordinary
                repository neighbors.

        4. For each first-hop repository:
              - Repeat the same process.
              - Sample at most second_hop neighbors.

        5. Once repository nodes have been selected,
           sample heterogeneous nodes attached to the
           selected repositories using bounded hybrid
           sampling.

        6. Construct the induced heterogeneous subgraph
           containing ONLY selected nodes and edges
           between selected nodes.

    IMPORTANT:

        This implementation does NOT include every
        filetype/package/user connected to selected
        repositories.

        Only sampled heterogeneous nodes are included.
    """

    def __init__(
        self,
        data,
        first_hop=10,
        second_hop=5,
        restart_prob=0.5,
        walk_length=10,
        walks_per_root=5,
        heterogeneous_neighbors=10,
        seed=42,
    ):

        self.data = data

        # --------------------------------------------------
        # Sampling parameters
        # --------------------------------------------------

        self.first_hop = first_hop

        self.second_hop = second_hop

        self.restart_prob = restart_prob

        self.walk_length = walk_length

        self.walks_per_root = walks_per_root

        # Number of heterogeneous nodes sampled per
        # repository for each heterogeneous relation.
        #
        # Example:
        #
        # repo -> package
        # repo -> user
        # repo -> filetype
        #
        # At most this many nodes are selected from
        # each relation for each repository.
        self.heterogeneous_neighbors = (
            heterogeneous_neighbors
        )

        self.random = random.Random(
            seed
        )

        # --------------------------------------------------
        # Meta-path definitions
        # --------------------------------------------------

        self.meta_paths = [

            # P1:
            # Repo -> Package -> Repo
            (
                (
                    "repo",
                    "uses_package",
                    "package",
                ),

                (
                    "package",
                    "used_by",
                    "repo",
                ),
            ),

            # P2:
            # Repo -> User -> Repo
            (
                (
                    "repo",
                    "owned_by",
                    "user",
                ),

                (
                    "user",
                    "owns",
                    "repo",
                ),
            ),

            # P3:
            # Repo -> Filetype -> Repo
            (
                (
                    "repo",
                    "contains",
                    "filetype",
                ),

                (
                    "filetype",
                    "present_in",
                    "repo",
                ),
            ),
        ]

        # --------------------------------------------------
        # Build graph adjacency
        # --------------------------------------------------

        self.adjacency = (
            self._build_adjacency()
        )

        # --------------------------------------------------
        # Build reverse adjacency
        #
        # This is useful because some heterogeneous
        # relationships may be stored in either direction.
        # --------------------------------------------------

        self.reverse_adjacency = (
            self._build_reverse_adjacency()
        )

        # --------------------------------------------------
        # Build repository-level meta-path graph
        # --------------------------------------------------

        self.meta_path_neighbors = (
            self._build_meta_path_neighbors()
        )

    # ======================================================
    # Build directed adjacency
    # ======================================================

    def _build_adjacency(self):

        adjacency = defaultdict(
            lambda: defaultdict(list)
        )

        for edge_type in self.data.edge_types:

            (
                src_type,
                relation,
                dst_type,
            ) = edge_type

            edge_index = self.data[
                edge_type
            ].edge_index

            src_nodes = (
                edge_index[0].tolist()
            )

            dst_nodes = (
                edge_index[1].tolist()
            )

            for src, dst in zip(
                src_nodes,
                dst_nodes,
            ):

                adjacency[
                    (
                        src_type,
                        src,
                    )
                ][
                    (
                        dst_type,
                        relation,
                    )
                ].append(
                    dst
                )

        return adjacency

    # ======================================================
    # Build reverse adjacency
    # ======================================================

    def _build_reverse_adjacency(self):

        reverse_adjacency = defaultdict(
            lambda: defaultdict(list)
        )

        for edge_type in self.data.edge_types:

            (
                src_type,
                relation,
                dst_type,
            ) = edge_type

            edge_index = self.data[
                edge_type
            ].edge_index

            src_nodes = (
                edge_index[0].tolist()
            )

            dst_nodes = (
                edge_index[1].tolist()
            )

            for src, dst in zip(
                src_nodes,
                dst_nodes,
            ):

                reverse_adjacency[
                    (
                        dst_type,
                        dst,
                    )
                ][
                    (
                        src_type,
                        relation,
                    )
                ].append(
                    src
                )

        return reverse_adjacency

    # ======================================================
    # Build meta-path repository neighbors
    # ======================================================

    def _build_meta_path_neighbors(self):

        meta_neighbors = defaultdict(
            lambda: defaultdict(set)
        )

        for meta_path_id, meta_path in enumerate(
            self.meta_paths
        ):

            first_edge = meta_path[0]

            second_edge = meta_path[1]

            (
                first_src_type,
                first_relation,
                first_dst_type,
            ) = first_edge

            (
                second_src_type,
                second_relation,
                second_dst_type,
            ) = second_edge

            # --------------------------------------------------
            # Only repository -> intermediate -> repository
            # paths are valid here.
            # --------------------------------------------------

            if first_src_type != "repo":
                continue

            if second_dst_type != "repo":
                continue

            # --------------------------------------------------
            # First edge:
            #
            # repo -> intermediate
            # --------------------------------------------------

            first_edge_index = (
                self.data[
                    first_edge
                ].edge_index
            )

            # --------------------------------------------------
            # Second edge:
            #
            # intermediate -> repo
            # --------------------------------------------------

            second_edge_index = (
                self.data[
                    second_edge
                ].edge_index
            )

            # --------------------------------------------------
            # intermediate -> repositories
            # --------------------------------------------------

            intermediate_to_repos = (
                defaultdict(set)
            )

            for (
                intermediate,
                repo,
            ) in zip(

                second_edge_index[
                    0
                ].tolist(),

                second_edge_index[
                    1
                ].tolist(),

            ):

                intermediate_to_repos[
                    intermediate
                ].add(
                    repo
                )

            # --------------------------------------------------
            # repo -> intermediate -> repo
            # --------------------------------------------------

            for (
                repo,
                intermediate,
            ) in zip(

                first_edge_index[
                    0
                ].tolist(),

                first_edge_index[
                    1
                ].tolist(),

            ):

                connected_repos = (
                    intermediate_to_repos.get(
                        intermediate,
                        set(),
                    )
                )

                for other_repo in (
                    connected_repos
                ):

                    # Do not include self
                    if other_repo == repo:
                        continue

                    meta_neighbors[
                        meta_path_id
                    ][
                        repo
                    ].add(
                        other_repo
                    )

        return meta_neighbors

    # ======================================================
    # Meta-path Random Walk with Restart
    # ======================================================

    def meta_path_random_walk(
        self,
        root_repo,
        meta_path_id,
    ):

        visited = set()

        neighbors_dict = (
            self.meta_path_neighbors[
                meta_path_id
            ]
        )

        # No meta-path neighbors
        if root_repo not in neighbors_dict:

            return visited

        for _ in range(
            self.walks_per_root
        ):

            current = root_repo

            for _ in range(
                self.walk_length
            ):

                # ------------------------------------------
                # Restart
                # ------------------------------------------

                if (
                    self.random.random()
                    < self.restart_prob
                ):

                    current = root_repo

                neighbors = list(
                    neighbors_dict.get(
                        current,
                        set(),
                    )
                )

                if len(neighbors) == 0:

                    current = root_repo

                    continue

                next_node = (
                    self.random.choice(
                        neighbors
                    )
                )

                if (
                    next_node
                    != root_repo
                ):

                    visited.add(
                        next_node
                    )

                current = next_node

        return visited

    # ======================================================
    # Get meta-path-guided repository candidates
    # ======================================================

    def get_meta_path_neighbors(
        self,
        root_repo,
    ):

        neighbors = set()

        for meta_path_id in range(
            len(
                self.meta_paths
            )
        ):

            visited = (
                self.meta_path_random_walk(

                    root_repo,

                    meta_path_id,

                )
            )

            neighbors.update(
                visited
            )

        return neighbors

    # ======================================================
    # Get direct repository neighbors
    # ======================================================

    def get_direct_repository_neighbors(
        self,
        repo,
    ):

        neighbors = set()

        # --------------------------------------------------
        # Search all outgoing edges from repo
        # --------------------------------------------------

        for (
            dst_type,
            relation,
        ), dst_nodes in self.adjacency.get(

            (
                "repo",
                repo,
            ),

            {}

        ).items():

            if dst_type != "repo":

                continue

            for dst in dst_nodes:

                if dst != repo:

                    neighbors.add(
                        dst
                    )

        # --------------------------------------------------
        # Search incoming edges to repo
        # --------------------------------------------------

        for (
            src_type,
            relation,
        ), src_nodes in self.reverse_adjacency.get(

            (
                "repo",
                repo,
            ),

            {}

        ).items():

            if src_type != "repo":

                continue

            for src in src_nodes:

                if src != repo:

                    neighbors.add(
                        src
                    )

        return neighbors

    # ======================================================
    # Hybrid repository neighbor sampling
    # ======================================================

    def hybrid_sample_repository_neighbors(
        self,
        repo,
        sample_size,
    ):

        """
        Hybrid sampling:

            1. Get meta-path-guided candidates.

            2. If enough meta-path candidates exist:
                   sample only from meta-path candidates.

            3. If fewer exist:
                   take all meta-path candidates
                   and fill remaining slots using
                   ordinary repository neighbors.
        """

        if sample_size <= 0:

            return []

        # --------------------------------------------------
        # Meta-path candidates
        # --------------------------------------------------

        meta_candidates = list(
            self.get_meta_path_neighbors(
                repo
            )
        )

        self.random.shuffle(
            meta_candidates
        )

        # --------------------------------------------------
        # If enough meta-path candidates
        # --------------------------------------------------

        if (
            len(meta_candidates)
            >= sample_size
        ):

            return (
                meta_candidates[
                    :sample_size
                ]
            )

        # --------------------------------------------------
        # Otherwise take all meta-path candidates
        # --------------------------------------------------

        selected = list(
            meta_candidates
        )

        selected_set = set(
            selected
        )

        # --------------------------------------------------
        # Ordinary repository candidates
        # --------------------------------------------------

        direct_candidates = list(

            self.get_direct_repository_neighbors(
                repo
            )

        )

        self.random.shuffle(
            direct_candidates
        )

        # --------------------------------------------------
        # Fill remaining slots
        # --------------------------------------------------

        for candidate in (
            direct_candidates
        ):

            if candidate == repo:

                continue

            if candidate in selected_set:

                continue

            selected.append(
                candidate
            )

            selected_set.add(
                candidate
            )

            if (
                len(selected)
                >= sample_size
            ):

                break

        return selected[
            :sample_size
        ]

    # ======================================================
    # Sample first hop
    # ======================================================

    def sample_first_hop(
        self,
        root_repo,
    ):

        return (
            self.hybrid_sample_repository_neighbors(

                root_repo,

                self.first_hop,

            )
        )

    # ======================================================
    # Sample second hop
    # ======================================================

    def sample_second_hop(
        self,
        first_hop_repo,
        already_selected,
    ):

        candidates = (
            self.hybrid_sample_repository_neighbors(

                first_hop_repo,

                self.second_hop,

            )
        )

        selected = []

        for repo in candidates:

            if repo in already_selected:

                continue

            selected.append(
                repo
            )

            if (
                len(selected)
                >= self.second_hop
            ):

                break

        return selected

    # ======================================================
    # Collect repository nodes
    # ======================================================

    def collect_repository_nodes(
        self,
        root_repo,
    ):

        sampled_repositories = {

            root_repo

        }

        # --------------------------------------------------
        # First hop
        # --------------------------------------------------

        hop1 = (
            self.sample_first_hop(
                root_repo
            )
        )

        for repo in hop1:

            sampled_repositories.add(
                repo
            )

        # --------------------------------------------------
        # Second hop
        # --------------------------------------------------

        for repo in hop1:

            hop2 = (
                self.sample_second_hop(

                    repo,

                    sampled_repositories,

                )
            )

            for second_repo in hop2:

                sampled_repositories.add(
                    second_repo
                )

        return sampled_repositories

    # ======================================================
    # Get heterogeneous neighbors of a repo
    # ======================================================

    def get_heterogeneous_neighbors(
        self,
        repo,
    ):

        """
        Returns direct heterogeneous neighbors
        of a repository.

        Each entry:

            (
                node_type,
                node_id,
                relation,
            )
        """

        neighbors = []

        # --------------------------------------------------
        # Outgoing edges
        # --------------------------------------------------

        for (
            dst_type,
            relation,
        ), dst_nodes in self.adjacency.get(

            (
                "repo",
                repo,
            ),

            {}

        ).items():

            if dst_type == "repo":

                continue

            for dst in dst_nodes:

                neighbors.append(

                    (
                        dst_type,
                        dst,
                        relation,
                    )

                )

        # --------------------------------------------------
        # Incoming edges
        # --------------------------------------------------

        for (
            src_type,
            relation,
        ), src_nodes in self.reverse_adjacency.get(

            (
                "repo",
                repo,
            ),

            {}

        ).items():

            if src_type == "repo":

                continue

            for src in src_nodes:

                neighbors.append(

                    (
                        src_type,
                        src,
                        relation,
                    )

                )

        return neighbors

    # ======================================================
    # Sample heterogeneous nodes
    # ======================================================

    def sample_heterogeneous_nodes(
        self,
        repository_nodes,
    ):

        """
        Sample heterogeneous nodes attached to
        the selected repositories.

        IMPORTANT:

        We do NOT include every connected node.

        For each repository and each node type:

            - if number of candidates <= K:
                  include all

            - otherwise:
                  randomly sample K

        This prevents high-degree filetype relations
        from causing the whole graph to be copied.
        """

        sampled_nodes = defaultdict(
            set
        )

        # --------------------------------------------------
        # Always include repositories
        # --------------------------------------------------

        sampled_nodes[
            "repo"
        ].update(
            repository_nodes
        )

        # --------------------------------------------------
        # Group candidates by:
        #
        # repo -> node type
        # --------------------------------------------------

        candidates = defaultdict(
            lambda: defaultdict(set)
        )

        for repo in repository_nodes:

            neighbors = (
                self.get_heterogeneous_neighbors(
                    repo
                )
            )

            for (
                node_type,
                node_id,
                relation,
            ) in neighbors:

                candidates[
                    repo
                ][
                    node_type
                ].add(
                    node_id
                )

        # --------------------------------------------------
        # Sample nodes
        # --------------------------------------------------

        for repo in repository_nodes:

            for (
                node_type,
                node_ids,
            ) in candidates[
                repo
            ].items():

                node_ids = list(
                    node_ids
                )

                # ------------------------------------------
                # No nodes
                # ------------------------------------------

                if len(node_ids) == 0:

                    continue

                # ------------------------------------------
                # If candidate count <= K
                #
                # Keep all.
                # ------------------------------------------

                if (
                    len(node_ids)
                    <= self.heterogeneous_neighbors
                ):

                    selected = node_ids

                # ------------------------------------------
                # Otherwise sample K.
                # ------------------------------------------

                else:

                    selected = (
                        self.random.sample(

                            node_ids,

                            self.heterogeneous_neighbors,

                        )
                    )

                sampled_nodes[
                    node_type
                ].update(
                    selected
                )

        return sampled_nodes

    # ======================================================
    # Collect all sampled nodes
    # ======================================================

    def collect_all_sampled_nodes(
        self,
        root_repos,
    ):

        # --------------------------------------------------
        # Repository sampling
        # --------------------------------------------------

        repository_nodes = set()

        for root_repo in root_repos:

            sampled = (
                self.collect_repository_nodes(

                    root_repo

                )
            )

            repository_nodes.update(
                sampled
            )

        # --------------------------------------------------
        # Heterogeneous sampling
        # --------------------------------------------------

        sampled_nodes = (
            self.sample_heterogeneous_nodes(

                repository_nodes

            )
        )

        return (
            repository_nodes,
            sampled_nodes,
        )

    # ======================================================
    # Build local node mapping
    # ======================================================

    def _build_local_mapping(
        self,
        sampled_nodes,
    ):

        local_mapping = {}

        for (
            node_type,
            node_ids,
        ) in sampled_nodes.items():

            sorted_ids = sorted(
                node_ids
            )

            local_mapping[
                node_type
            ] = {

                old_id: new_id

                for new_id, old_id

                in enumerate(
                    sorted_ids
                )

            }

        return local_mapping

    # ======================================================
    # Build sampled HeteroData
    # ======================================================

    def build_subgraph(
        self,
        root_repos,
    ):

        # --------------------------------------------------
        # Convert tensor
        # --------------------------------------------------

        if torch.is_tensor(
            root_repos
        ):

            root_repos = (
                root_repos.tolist()
            )

        root_repos = list(
            root_repos
        )

        # --------------------------------------------------
        # Collect sampled nodes
        # --------------------------------------------------

        (
            repository_nodes,
            sampled_nodes,
        ) = self.collect_all_sampled_nodes(

            root_repos

        )

        # --------------------------------------------------
        # Build local IDs
        # --------------------------------------------------

        local_mapping = (
            self._build_local_mapping(

                sampled_nodes

            )
        )

        # --------------------------------------------------
        # Create HeteroData
        # --------------------------------------------------

        subgraph = HeteroData()

        # --------------------------------------------------
        # Add node features
        # --------------------------------------------------

        for (
            node_type,
            mapping,
        ) in local_mapping.items():

            if len(mapping) == 0:

                continue

            original_ids = list(
                mapping.keys()
            )

            original_ids_tensor = (
                torch.tensor(

                    original_ids,

                    dtype=torch.long,

                )
            )

            # ----------------------------------------------
            # Copy node features
            # ----------------------------------------------

            subgraph[
                node_type
            ].x = self.data[
                node_type
            ].x[
                original_ids_tensor
            ]

            # ----------------------------------------------
            # Store original IDs
            # ----------------------------------------------

            subgraph[
                node_type
            ].original_ids = (

                original_ids_tensor

            )

        # --------------------------------------------------
        # Add only edges connecting sampled nodes
        # --------------------------------------------------

        for edge_type in (
            self.data.edge_types
        ):

            (
                src_type,
                relation,
                dst_type,
            ) = edge_type

            # ----------------------------------------------
            # Both node types must be sampled
            # ----------------------------------------------

            if (
                src_type
                not in local_mapping
            ):

                continue

            if (
                dst_type
                not in local_mapping
            ):

                continue

            src_mapping = (
                local_mapping[
                    src_type
                ]
            )

            dst_mapping = (
                local_mapping[
                    dst_type
                ]
            )

            original_edge_index = (
                self.data[
                    edge_type
                ].edge_index
            )

            new_src = []

            new_dst = []

            # ----------------------------------------------
            # Keep only induced edges
            # ----------------------------------------------

            for (
                src,
                dst,
            ) in zip(

                original_edge_index[
                    0
                ].tolist(),

                original_edge_index[
                    1
                ].tolist(),

            ):

                if (
                    src
                    not in src_mapping
                ):

                    continue

                if (
                    dst
                    not in dst_mapping
                ):

                    continue

                new_src.append(

                    src_mapping[
                        src
                    ]

                )

                new_dst.append(

                    dst_mapping[
                        dst
                    ]

                )

            # ----------------------------------------------
            # Add edge type
            # ----------------------------------------------

            if len(new_src) > 0:

                subgraph[
                    edge_type
                ].edge_index = (

                    torch.tensor(

                        [
                            new_src,
                            new_dst,
                        ],

                        dtype=torch.long,

                    )

                )

        # --------------------------------------------------
        # Map root repository IDs
        # --------------------------------------------------

        root_local_ids = []

        repo_mapping = (
            local_mapping.get(
                "repo",
                {}
            )
        )

        for repo in root_repos:

            if repo in repo_mapping:

                root_local_ids.append(

                    repo_mapping[
                        repo
                    ]

                )

        subgraph.root_repos = (
            torch.tensor(

                root_local_ids,

                dtype=torch.long,

            )
        )

        # --------------------------------------------------
        # Store original root IDs
        # --------------------------------------------------

        subgraph.root_repos_original = (
            torch.tensor(

                [

                    repo

                    for repo in root_repos

                    if repo
                    in repo_mapping

                ],

                dtype=torch.long,

            )
        )

        return subgraph

    # ======================================================
    # Batch sampling
    # ======================================================

    def sample_batch(
        self,
        root_repos,
    ):

        return self.build_subgraph(

            root_repos

        )


# ==========================================================
# Example Usage
# ==========================================================

if __name__ == "__main__":

    # ------------------------------------------------------
    # Load graph
    # ------------------------------------------------------

    data = torch.load(

        "graph.pt",

        map_location="cpu",

        weights_only=False,

    )

    # ------------------------------------------------------
    # Create sampler
    # ------------------------------------------------------

    sampler = CLAHGHybridSampler(

        data,

        first_hop=10,

        second_hop=5,

        restart_prob=0.5,

        walk_length=10,

        walks_per_root=5,

        heterogeneous_neighbors=10,

        seed=42,

    )

    # ------------------------------------------------------
    # Test with a single root repository
    # ------------------------------------------------------

    root_repos = [

        0,

    ]

    # ------------------------------------------------------
    # Sample
    # ------------------------------------------------------

    subgraph = sampler.sample_batch(

        root_repos

    )

    # ------------------------------------------------------
    # Print
    # ------------------------------------------------------

    print(
        "\nSampled Subgraph"
    )

    print(
        "=============================="
    )

    print(

        "Original root repositories:",

        subgraph.root_repos_original.tolist()

    )

    print(

        "Local root repositories:",

        subgraph.root_repos.tolist()

    )

    # ------------------------------------------------------
    # Node information
    # ------------------------------------------------------

    print(
        "\nNode Types:"
    )

    for node_type in (
        subgraph.node_types
    ):

        original_ids = (

            subgraph[
                node_type
            ].original_ids

        )

        print(

            f"{node_type:12s} -> "

            f"nodes = "

            f"{subgraph[node_type].x.shape[0]:6d} "

            f"features = "

            f"{subgraph[node_type].x.shape[1]:4d}"

        )

    # ------------------------------------------------------
    # Edge information
    # ------------------------------------------------------

    print(
        "\nEdge Types:"
    )

    for edge_type in (
        subgraph.edge_types
    ):

        print(

            f"{edge_type} -> "

            f"{subgraph[edge_type].edge_index.shape[1]} edges"

        )