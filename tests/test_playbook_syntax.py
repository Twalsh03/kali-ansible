"""Unit tests for Ansible playbook syntax and structure validation."""

import os
import subprocess

import pytest
import yaml


class TestPlaybookSyntax:
    """Tests for playbook YAML syntax and Ansible syntax validation."""

    def test_playbook_file_exists(self, playbook_path):
        """Verify the main playbook file exists."""
        assert os.path.isfile(playbook_path), (
            f"Playbook file not found at {playbook_path}"
        )

    def test_playbook_is_valid_yaml(self, playbook_path):
        """Verify the playbook is valid YAML."""
        with open(playbook_path, "r") as f:
            try:
                content = yaml.safe_load(f)
            except yaml.YAMLError as e:
                pytest.fail(f"Playbook is not valid YAML: {e}")
        assert content is not None, "Playbook is empty"

    def test_playbook_is_list(self, playbook_content):
        """Verify the playbook is a list of plays (Ansible requirement)."""
        assert isinstance(playbook_content, list), (
            "Playbook must be a list of plays"
        )

    def test_playbook_has_at_least_one_play(self, playbook_content):
        """Verify the playbook has at least one play defined."""
        assert len(playbook_content) >= 1, (
            "Playbook must have at least one play"
        )

    def test_play_has_required_keys(self, playbook_content):
        """Verify each play has required keys (hosts, tasks)."""
        required_keys = {"hosts"}
        for i, play in enumerate(playbook_content):
            assert isinstance(play, dict), f"Play {i} is not a dictionary"
            missing = required_keys - set(play.keys())
            assert not missing, (
                f"Play {i} missing required keys: {missing}"
            )

    def test_play_has_name(self, playbook_content):
        """Verify each play has a name for readability."""
        for i, play in enumerate(playbook_content):
            assert "name" in play, f"Play {i} should have a 'name' field"
            assert play["name"].strip(), f"Play {i} has an empty name"

    def test_play_connection_type(self, playbook_content):
        """Verify connection type is set appropriately."""
        for play in playbook_content:
            if "connection" in play:
                valid_connections = ["local", "ssh", "paramiko", "smart"]
                assert play["connection"] in valid_connections, (
                    f"Invalid connection type: {play['connection']}"
                )

    def test_play_hosts_defined(self, playbook_content):
        """Verify hosts field is not empty in each play."""
        for i, play in enumerate(playbook_content):
            assert play.get("hosts"), (
                f"Play {i} has empty or missing 'hosts' field"
            )

    def test_tasks_are_list(self, playbook_content):
        """Verify tasks section is a list."""
        for i, play in enumerate(playbook_content):
            if "tasks" in play:
                assert isinstance(play["tasks"], list), (
                    f"Play {i} 'tasks' must be a list"
                )

    def test_each_task_has_module(self, playbook_content):
        """Verify each task uses an Ansible module."""
        ansible_keys = {
            "name", "when", "register", "become", "become_user",
            "tags", "loop", "loop_control", "with_items", "notify",
            "ignore_errors", "changed_when", "failed_when", "vars",
            "block", "rescue", "always", "environment", "no_log",
        }
        for play in playbook_content:
            if "tasks" not in play:
                continue
            for i, task in enumerate(play["tasks"]):
                if task is None:
                    continue
                task_keys = set(task.keys()) - ansible_keys
                assert len(task_keys) >= 1, (
                    f"Task {i} ({task.get('name', 'unnamed')}) "
                    f"does not specify any module"
                )

    def test_ansible_syntax_check(self, playbook_path, playbook_dir):
        """Run ansible-playbook --syntax-check to validate playbook."""
        result = subprocess.run(
            [
                "ansible-playbook",
                "--syntax-check",
                "-i", os.path.join(playbook_dir, "ansible", "local.ini"),
                playbook_path,
            ],
            capture_output=True,
            text=True,
            cwd=playbook_dir,
        )
        assert result.returncode == 0, (
            f"Ansible syntax check failed:\n"
            f"stdout: {result.stdout}\n"
            f"stderr: {result.stderr}"
        )

    def test_no_deprecated_modules(self, playbook_content):
        """Verify no deprecated module formats are used."""
        deprecated_modules = [
            "include",  # replaced by include_tasks
            "apt_key",  # deprecated in newer Ansible
        ]
        for play in playbook_content:
            if "tasks" not in play:
                continue
            for task in play["tasks"]:
                if task is None:
                    continue
                for dep_module in deprecated_modules:
                    assert dep_module not in task, (
                        f"Task '{task.get('name', 'unnamed')}' uses "
                        f"deprecated module: {dep_module}"
                    )

    def test_fqcn_module_names(self, playbook_content):
        """Verify tasks use fully qualified collection names (FQCN)."""
        ansible_keys = {
            "name", "when", "register", "become", "become_user",
            "tags", "loop", "loop_control", "with_items", "notify",
            "ignore_errors", "changed_when", "failed_when", "vars",
            "block", "rescue", "always", "environment", "no_log",
        }
        for play in playbook_content:
            if "tasks" not in play:
                continue
            for task in play["tasks"]:
                if task is None:
                    continue
                modules_used = set(task.keys()) - ansible_keys
                for module in modules_used:
                    assert "." in module, (
                        f"Task '{task.get('name', 'unnamed')}' uses "
                        f"short module name '{module}'. "
                        f"Use FQCN (e.g., ansible.builtin.{module})"
                    )
