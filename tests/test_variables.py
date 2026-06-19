"""Unit tests for Ansible variable definitions and validation."""

import os
import re

import pytest
import yaml


class TestVariablesFileStructure:
    """Tests for the variables file structure and format."""

    def test_variables_file_exists(self, variables_path):
        """Verify the group variables file exists."""
        assert os.path.isfile(variables_path), (
            f"Variables file not found at {variables_path}"
        )

    def test_variables_is_valid_yaml(self, variables_path):
        """Verify the variables file is valid YAML."""
        with open(variables_path, "r") as f:
            try:
                content = yaml.safe_load(f)
            except yaml.YAMLError as e:
                pytest.fail(f"Variables file is not valid YAML: {e}")
        assert content is not None, "Variables file is empty"

    def test_variables_is_dict(self, variables_content):
        """Verify variables file is a dictionary at top level."""
        assert isinstance(variables_content, dict), (
            "Variables file must be a YAML dictionary"
        )

    def test_group_vars_directory_structure(self, playbook_dir):
        """Verify group_vars directory structure is correct."""
        group_vars = os.path.join(playbook_dir, "group_vars")
        assert os.path.isdir(group_vars), "group_vars directory missing"
        localhost_dir = os.path.join(group_vars, "localhost")
        assert os.path.isdir(localhost_dir), (
            "group_vars/localhost directory missing"
        )


class TestAptPackagesVariable:
    """Tests for the apt_packages variable definition."""

    def test_apt_packages_defined(self, variables_content):
        """Verify apt_packages variable is defined."""
        assert "apt_packages" in variables_content, (
            "apt_packages variable not defined"
        )

    def test_apt_packages_is_list(self, variables_content):
        """Verify apt_packages is a list."""
        assert isinstance(variables_content["apt_packages"], list), (
            "apt_packages must be a list"
        )

    def test_apt_packages_not_empty(self, variables_content):
        """Verify apt_packages list is not empty."""
        assert len(variables_content["apt_packages"]) > 0, (
            "apt_packages list must not be empty"
        )

    def test_apt_packages_are_strings(self, variables_content):
        """Verify all apt packages are strings."""
        for pkg in variables_content["apt_packages"]:
            assert isinstance(pkg, str), (
                f"Package '{pkg}' must be a string"
            )

    def test_apt_packages_no_duplicates(self, variables_content):
        """Verify there are no duplicate packages."""
        packages = variables_content["apt_packages"]
        duplicates = [p for p in packages if packages.count(p) > 1]
        assert not duplicates, (
            f"Duplicate packages found: {set(duplicates)}"
        )

    def test_apt_packages_lowercase(self, variables_content):
        """Verify package names are lowercase (Debian convention)."""
        for pkg in variables_content["apt_packages"]:
            assert pkg == pkg.lower(), (
                f"Package '{pkg}' should be lowercase"
            )

    def test_apt_packages_no_whitespace(self, variables_content):
        """Verify package names have no leading/trailing whitespace."""
        for pkg in variables_content["apt_packages"]:
            assert pkg == pkg.strip(), (
                f"Package '{pkg}' has leading/trailing whitespace"
            )

    def test_apt_packages_valid_names(self, variables_content):
        """Verify package names match Debian naming convention."""
        # Debian package names: lowercase, digits, +, -, . (must start with alnum)
        pattern = re.compile(r"^[a-z0-9][a-z0-9.+\-]*$")
        for pkg in variables_content["apt_packages"]:
            assert pattern.match(pkg), (
                f"Package '{pkg}' does not match Debian naming convention"
            )

    def test_apt_packages_sorted(self, variables_content):
        """Verify apt_packages list is sorted alphabetically."""
        packages = variables_content["apt_packages"]
        sorted_packages = sorted(packages)
        assert packages == sorted_packages, (
            f"apt_packages should be sorted alphabetically. "
            f"Expected order starts with: {sorted_packages[:5]}"
        )


class TestPipPackagesVariable:
    """Tests for the pip_packages variable definition."""

    def test_pip_packages_defined(self, variables_content):
        """Verify pip_packages variable is defined."""
        assert "pip_packages" in variables_content, (
            "pip_packages variable not defined"
        )

    def test_pip_packages_is_list(self, variables_content):
        """Verify pip_packages is a list."""
        assert isinstance(variables_content["pip_packages"], list), (
            "pip_packages must be a list"
        )

    def test_pip_packages_not_empty(self, variables_content):
        """Verify pip_packages list is not empty."""
        assert len(variables_content["pip_packages"]) > 0, (
            "pip_packages list must not be empty"
        )

    def test_pip_packages_are_strings(self, variables_content):
        """Verify all pip packages are strings."""
        for pkg in variables_content["pip_packages"]:
            assert isinstance(pkg, str), (
                f"Package '{pkg}' must be a string"
            )

    def test_pip_packages_no_duplicates(self, variables_content):
        """Verify there are no duplicate pip packages."""
        packages = variables_content["pip_packages"]
        duplicates = [p for p in packages if packages.count(p) > 1]
        assert not duplicates, (
            f"Duplicate pip packages found: {set(duplicates)}"
        )

    def test_pip_packages_no_whitespace(self, variables_content):
        """Verify pip package names have no leading/trailing whitespace."""
        for pkg in variables_content["pip_packages"]:
            assert pkg == pkg.strip(), (
                f"Package '{pkg}' has leading/trailing whitespace"
            )

    def test_pip_packages_valid_names(self, variables_content):
        """Verify pip package names match PyPI naming convention."""
        # PyPI names: letters, numbers, -, _, .
        pattern = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._\-]*$")
        for pkg in variables_content["pip_packages"]:
            assert pattern.match(pkg), (
                f"Package '{pkg}' does not match PyPI naming convention"
            )


class TestGitReposVariable:
    """Tests for the git_repos variable definition."""

    def test_git_repos_defined(self, variables_content):
        """Verify git_repos variable is defined."""
        assert "git_repos" in variables_content, (
            "git_repos variable not defined"
        )

    def test_git_repos_is_list(self, variables_content):
        """Verify git_repos is a list."""
        assert isinstance(variables_content["git_repos"], list), (
            "git_repos must be a list"
        )

    def test_git_repos_not_empty(self, variables_content):
        """Verify git_repos list is not empty."""
        assert len(variables_content["git_repos"]) > 0, (
            "git_repos list must not be empty"
        )

    def test_git_repos_have_required_keys(self, variables_content):
        """Verify each git repo entry has required keys."""
        required_keys = {"path", "dir_name", "repo"}
        for i, repo in enumerate(variables_content["git_repos"]):
            assert isinstance(repo, dict), (
                f"Git repo entry {i} must be a dictionary"
            )
            missing = required_keys - set(repo.keys())
            assert not missing, (
                f"Git repo entry {i} missing keys: {missing}"
            )

    def test_git_repos_urls_valid(self, variables_content):
        """Verify git repo URLs are valid HTTPS URLs."""
        url_pattern = re.compile(r"^https://github\.com/.+/.+$")
        for repo in variables_content["git_repos"]:
            assert url_pattern.match(repo["repo"]), (
                f"Repo URL '{repo['repo']}' is not a valid GitHub HTTPS URL"
            )

    def test_git_repos_paths_absolute(self, variables_content):
        """Verify git repo destination paths are absolute."""
        for repo in variables_content["git_repos"]:
            assert repo["path"].startswith("/"), (
                f"Repo path '{repo['path']}' must be absolute"
            )

    def test_git_repos_dir_names_not_empty(self, variables_content):
        """Verify git repo directory names are not empty."""
        for repo in variables_content["git_repos"]:
            assert repo["dir_name"].strip(), (
                f"Repo dir_name for '{repo['repo']}' is empty"
            )

    def test_git_repos_no_duplicate_destinations(self, variables_content):
        """Verify no two repos clone to the same destination."""
        destinations = [
            f"{repo['path']}/{repo['dir_name']}"
            for repo in variables_content["git_repos"]
        ]
        duplicates = [d for d in destinations if destinations.count(d) > 1]
        assert not duplicates, (
            f"Duplicate destinations found: {set(duplicates)}"
        )

    def test_git_repos_no_duplicate_urls(self, variables_content):
        """Verify no duplicate repo URLs."""
        urls = [repo["repo"] for repo in variables_content["git_repos"]]
        duplicates = [u for u in urls if urls.count(u) > 1]
        assert not duplicates, (
            f"Duplicate repo URLs found: {set(duplicates)}"
        )


class TestLocalUserVariable:
    """Tests for the local_user variable definition."""

    def test_local_user_defined(self, variables_content):
        """Verify local_user variable is defined."""
        assert "local_user" in variables_content, (
            "local_user variable not defined"
        )

    def test_local_user_is_string(self, variables_content):
        """Verify local_user is a string."""
        assert isinstance(variables_content["local_user"], str), (
            "local_user must be a string"
        )

    def test_local_user_not_empty(self, variables_content):
        """Verify local_user is not empty."""
        assert variables_content["local_user"].strip(), (
            "local_user must not be empty"
        )

    def test_local_user_valid_linux_username(self, variables_content):
        """Verify local_user matches Linux username conventions."""
        # Linux usernames: start with letter or _, then letters, digits, -, _
        pattern = re.compile(r"^[a-z_][a-z0-9_-]*$")
        username = variables_content["local_user"]
        assert pattern.match(username), (
            f"Username '{username}' does not match Linux naming convention"
        )

    def test_local_user_not_root(self, variables_content):
        """Verify local_user is not 'root' for security."""
        assert variables_content["local_user"] != "root", (
            "local_user should not be 'root'"
        )

    def test_local_user_length(self, variables_content):
        """Verify local_user length is within Linux limits (max 32)."""
        username = variables_content["local_user"]
        assert len(username) <= 32, (
            f"Username '{username}' exceeds 32 character limit"
        )
