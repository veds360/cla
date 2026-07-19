class NodeMapper:

    def __init__(self):

        self.repo_map = {}
        self.package_map = {}
        self.user_map = {}
        self.filetype_map = {}

        self.repo_names = []
        self.package_names = []
        self.user_names = []
        self.filetype_names = []

    def repo(self, name):

        if name not in self.repo_map:
            idx = len(self.repo_map)
            self.repo_map[name] = idx
            self.repo_names.append(name)

        return self.repo_map[name]

    def package(self, name):

        if name not in self.package_map:
            idx = len(self.package_map)
            self.package_map[name] = idx
            self.package_names.append(name)

        return self.package_map[name]

    def user(self, name):

        if name not in self.user_map:
            idx = len(self.user_map)
            self.user_map[name] = idx
            self.user_names.append(name)

        return self.user_map[name]

    def filetype(self, ext):

        if ext not in self.filetype_map:
            idx = len(self.filetype_map)
            self.filetype_map[ext] = idx
            self.filetype_names.append(ext)

        return self.filetype_map[ext]