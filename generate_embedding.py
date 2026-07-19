import json

from node_mapper import NodeMapper
from graph_builder import GraphBuilder

from text_embedding import (
    TextEmbeddingGenerator
)


# ============================================================
# Load Dataset
# ============================================================

with open(
    "dataset.json",
    "r",
    encoding="utf-8",
) as f:

    dataset = json.load(f)


# ============================================================
# Build mappings
# ============================================================

mapper = NodeMapper()

graph_builder = GraphBuilder(
    mapper
)

# Build graph once to populate mappings
graph_builder.build(
    dataset
)


# ============================================================
# Generate embeddings
# ============================================================

generator = TextEmbeddingGenerator()

embeddings = generator.generate_all(
    dataset,
    mapper,
)


# ============================================================
# Save embeddings
# ============================================================

generator.save_embeddings(
    embeddings,
    output_dir="embeddings",
)


print("\nDone.")