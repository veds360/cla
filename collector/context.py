# context.py

from github_client import GitHubClient


class CollectorContext:

    def __init__(
        self,
        owner,
        repo,
    ):

        self.owner = owner
        self.repo = repo

        self.client = GitHubClient()

        ##################################################
        # Internal cache
        ##################################################

        self._repo_data = None

        self._tree = None

        self._commits = None

        self._issues = None

        self._pulls = None

        self._releases = None

        self._contributors = None

    ##################################################
    # Repository
    ##################################################

    @property
    def repo_data(self):

        if self._repo_data is None:

            self._repo_data = self.client.get_repo(
                self.owner,
                self.repo,
            )

        return self._repo_data

    ##################################################
    # Default branch
    ##################################################

    @property
    def default_branch(self):

        return self.repo_data.get(
            "default_branch",
            "main",
        )

    ##################################################
    # Tree
    ##################################################

    def get_tree(self):

        if self._tree is None:

            self._tree = self.client.get_tree(

                self.owner,

                self.repo,

                self.default_branch,

            )

        return self._tree

    ##################################################
    # Commits
    ##################################################

    def get_commits(self):

        if self._commits is None:

            self._commits = self.client.get_all_commits(

                self.owner,

                self.repo,

            )

        return self._commits

    ##################################################
    # Issues
    ##################################################

    def get_issues(self):

        if self._issues is None:

            self._issues = self.client.get_all_issues(

                self.owner,

                self.repo,

            )

        return self._issues

    ##################################################
    # Pull Requests
    ##################################################

    def get_pulls(self):

        if self._pulls is None:

            self._pulls = self.client.get_all_pulls(

                self.owner,

                self.repo,

            )

        return self._pulls

    ##################################################
    # Releases
    ##################################################

    def get_releases(self):

        if self._releases is None:

            self._releases = self.client.get_all_releases(

                self.owner,

                self.repo,

            )

        return self._releases

    ##################################################
    # Contributors
    ##################################################

    def get_contributors(self):

        if self._contributors is None:

            self._contributors = self.client.get_all_contributors(

                self.owner,

                self.repo,

            )

        return self._contributors