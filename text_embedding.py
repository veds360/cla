import os
import torch

from sentence_transformers import SentenceTransformer


class TextEmbeddingGenerator:

    def __init__(
        self,
        model_name="all-MiniLM-L6-v2",
        device=None,
    ):

        # Automatically select GPU if available
        if device is None:

            device = (
                "cuda"
                if torch.cuda.is_available()
                else "cpu"
            )

        self.device = device

        print(f"Using device: {self.device}")

        # Load pretrained sentence transformer
        self.model = SentenceTransformer(
            model_name,
            device=self.device,
        )

        # Embedding dimension
        self.embedding_dim = self.model.get_embedding_dimension()

        print(
            f"Embedding dimension: {self.embedding_dim}"
        )

    ##########################################################

    def encode_texts(
        self,
        texts,
        batch_size=32,
    ):

        if len(texts) == 0:

            return torch.empty(
                (0, self.embedding_dim),
                dtype=torch.float32,
            )

        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=True,
            convert_to_tensor=True,
            normalize_embeddings=True,
        )

        return embeddings.cpu().float()

    ##########################################################

    def create_repo_text(
        self,
        repo,
    ):

        full_name = repo.get(
            "full_name",
            "",
        )

        description = repo.get(
            "description",
            "",
        )

        ecosystem = repo.get(
            "ecosystem",
            "",
        )

        language = repo.get(
            "language",
            "",
        )

        is_fork = repo.get(
            "is_fork",
            False,
        )

        is_archived = repo.get(
            "is_archived",
            False,
        )

        text = (
            f"Repository: {full_name}. "
            f"Description: {description}. "
            f"Ecosystem: {ecosystem}. "
            f"Language: {language}. "
            f"Fork: {is_fork}. "
            f"Archived: {is_archived}."
        )

        return text

    ##########################################################

    def create_package_text(
        self,
        package_name,
        ecosystem,
    ):

        return (
            f"Package: {package_name}. "
            f"Ecosystem: {ecosystem}."
        )

    ##########################################################

    def create_user_text(
        self,
        username,
        account_type=None,
    ):

        if account_type is None:

            account_type = "unknown"

        return (
            f"GitHub user or organization: "
            f"{username}. "
            f"Account type: {account_type}."
        )

    ##########################################################

    def create_filetype_text(
        self,
        extension,
    ):

        extension_to_language = {

            ".js": "JavaScript",
            ".jsx": "JavaScript React",
            ".ts": "TypeScript",
            ".tsx": "TypeScript React",

            ".py": "Python",

            ".java": "Java",

            ".c": "C",
            ".h": "C header",

            ".cpp": "C++",
            ".hpp": "C++ header",

            ".go": "Go",

            ".rs": "Rust",

            ".rb": "Ruby",

            ".php": "PHP",

            ".cs": "C#",

            ".swift": "Swift",

            ".kt": "Kotlin",

            ".sh": "Shell script",

            ".yaml": "YAML configuration",
            ".yml": "YAML configuration",

            ".json": "JSON data",

            ".xml": "XML data",

            ".html": "HTML",
            ".css": "CSS",

            ".exe": "Executable binary",
            ".dll": "Dynamic library",

        }

        language = extension_to_language.get(
            extension.lower(),
            "Unknown file type",
        )

        return (
            f"File extension: {extension}. "
            f"Category: {language}."
        )

    ##########################################################

    def generate_all(
        self,
        dataset,
        mapper,
    ):

        ######################################################
        # Repository texts
        ######################################################

        repo_texts = []

        for repo in dataset:

            repo_texts.append(
                self.create_repo_text(repo)
            )

        ######################################################
        # Package texts
        ######################################################

        package_texts = []

        package_ecosystems = {}

        for repo in dataset:

            package_name = repo["package"]

            ecosystem = repo.get(
                "ecosystem",
                "",
            )

            package_ecosystems[
                package_name
            ] = ecosystem

        for package_name in mapper.package_names:

            ecosystem = package_ecosystems.get(
                package_name,
                "",
            )

            package_texts.append(
                self.create_package_text(
                    package_name,
                    ecosystem,
                )
            )

        ######################################################
        # User texts
        ######################################################

        user_texts = []

        for username in mapper.user_names:

            user_texts.append(
                self.create_user_text(
                    username
                )
            )

        ######################################################
        # Filetype texts
        ######################################################

        filetype_texts = []

        for extension in mapper.filetype_names:

            filetype_texts.append(
                self.create_filetype_text(
                    extension
                )
            )

        ######################################################
        # Generate embeddings
        ######################################################

        print(
            "\nGenerating repository embeddings..."
        )

        repo_embeddings = self.encode_texts(
            repo_texts
        )

        print(
            "\nGenerating package embeddings..."
        )

        package_embeddings = self.encode_texts(
            package_texts
        )

        print(
            "\nGenerating user embeddings..."
        )

        user_embeddings = self.encode_texts(
            user_texts
        )

        print(
            "\nGenerating filetype embeddings..."
        )

        filetype_embeddings = self.encode_texts(
            filetype_texts
        )

        ######################################################

        return {
            "repo": repo_embeddings,
            "package": package_embeddings,
            "user": user_embeddings,
            "filetype": filetype_embeddings,
        }

    ##########################################################

    def save_embeddings(
        self,
        embeddings,
        output_dir="embeddings",
    ):

        os.makedirs(
            output_dir,
            exist_ok=True,
        )

        for node_type, embedding in embeddings.items():

            path = os.path.join(
                output_dir,
                f"{node_type}_embeddings.pt",
            )

            torch.save(
                embedding,
                path,
            )

            print(
                f"Saved {node_type} embeddings → {path}"
            )

    ##########################################################

    def load_embeddings(
        self,
        output_dir="embeddings",
    ):

        embeddings = {}

        for node_type in [
            "repo",
            "package",
            "user",
            "filetype",
        ]:

            path = os.path.join(
                output_dir,
                f"{node_type}_embeddings.pt",
            )

            embeddings[node_type] = torch.load(
                path,
                weights_only=True,
            )

        return embeddings