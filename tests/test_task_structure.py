"""Unit tests for Ansible task structure, modules, and best practices."""

import os
import subprocess

import pytest
import yaml


class TestTaskStructure:
    """Tests for individual task definitions within the playbook."""

    def test_all_tasks_have_names(self, playbook_content):
        """Verify all tasks have descriptive names."""
        for play in playbook_content:
            if "tasks" not in play:
                continue
            for i, task in enumerate(play["tasks"]):
                if task is None:
                    continue
                assert "name" in task, (
                    f"Task {i} in play '{play.get('name')}' "
                    f"is missing a 'name' field"
                )

    def test_task_names_are_descriptive(self, playbook_content):
        """Verify task names are non-empty and descriptive."""
        for play in playbook_content:
            if "tasks" not in play:
                continue
            for task in play["tasks"]:
                if task is None:
                    continue
                name = task.get("name", "")
                assert len(name) >= 5, (
                    f"Task name '{name}' is too short to be descriptive"
                )

    def test_task_names_unique(self, playbook_content):
        """Verify task names are unique within a play."""
        for play in playbook_content:
            if "tasks" not in play:
                continue
            names = [
                task.get("name")
                for task in play["tasks"]
                if task is not None and "name" in task
            ]
            duplicates = [n for n in names if names.count(n) > 1]
            assert not duplicates, (
                f"Duplicate task names in play '{play.get('name')}': "
                f"{set(duplicates)}"
            )


class TestAptTaskModule:
    """Tests for the apt package installation task."""

    def _get_apt_task(self, playbook_content):
        """Extract the apt installation task from the playbook."""
        for play in playbook_content:
            if "tasks" not in play:
                continue
            for task in play["tasks"]:
                if task is None:
                    continue
                if "ansible.builtin.apt" in task:
                    return task
        return None

    def test_apt_task_exists(self, playbook_content):
        """Verify an apt installation task exists."""
        task = self._get_apt_task(playbook_content)
        assert task is not None, "No apt installation task found"

    def test_apt_task_uses_loop(self, playbook_content):
        """Verify apt task uses loop for package iteration."""
        task = self._get_apt_task(playbook_content)
        if task is None:
            pytest.skip("No apt task found")
        assert "loop" in task, (
            "Apt task should use 'loop' for iterating packages"
        )

    def test_apt_task_state_present(self, playbook_content):
        """Verify apt task sets state to present."""
        task = self._get_apt_task(playbook_content)
        if task is None:
            pytest.skip("No apt task found")
        apt_config = task["ansible.builtin.apt"]
        assert apt_config.get("state") == "present", (
            "Apt task should specify state: present"
        )

    def test_apt_task_references_variable(self, playbook_content):
        """Verify apt task references the apt_packages variable."""
        task = self._get_apt_task(playbook_content)
        if task is None:
            pytest.skip("No apt task found")
        loop_var = task.get("loop", "")
        assert "apt_packages" in str(loop_var), (
            "Apt task loop should reference 'apt_packages' variable"
        )


class TestPipTaskModule:
    """Tests for the pip package installation task."""

    def _get_pip_task(self, playbook_content):
        """Extract the pip installation task from the playbook."""
        for play in playbook_content:
            if "tasks" not in play:
                continue
            for task in play["tasks"]:
                if task is None:
                    continue
                if "ansible.builtin.pip" in task:
                    return task
        return None

    def test_pip_task_exists(self, playbook_content):
        """Verify a pip installation task exists."""
        task = self._get_pip_task(playbook_content)
        assert task is not None, "No pip installation task found"

    def test_pip_task_uses_loop(self, playbook_content):
        """Verify pip task uses loop for package iteration."""
        task = self._get_pip_task(playbook_content)
        if task is None:
            pytest.skip("No pip task found")
        assert "loop" in task, (
            "Pip task should use 'loop' for iterating packages"
        )

    def test_pip_task_state_present(self, playbook_content):
        """Verify pip task sets state to present."""
        task = self._get_pip_task(playbook_content)
        if task is None:
            pytest.skip("No pip task found")
        pip_config = task["ansible.builtin.pip"]
        assert pip_config.get("state") == "present", (
            "Pip task should specify state: present"
        )

    def test_pip_task_references_variable(self, playbook_content):
        """Verify pip task references the pip_packages variable."""
        task = self._get_pip_task(playbook_content)
        if task is None:
            pytest.skip("No pip task found")
        loop_var = task.get("loop", "")
        assert "pip_packages" in str(loop_var), (
            "Pip task loop should reference 'pip_packages' variable"
        )


class TestUserTaskModule:
    """Tests for the user creation task."""

    def _get_user_task(self, playbook_content):
        """Extract the user creation task from the playbook."""
        for play in playbook_content:
            if "tasks" not in play:
                continue
            for task in play["tasks"]:
                if task is None:
                    continue
                if "ansible.builtin.user" in task:
                    return task
        return None

    def test_user_task_exists(self, playbook_content):
        """Verify a user creation task exists."""
        task = self._get_user_task(playbook_content)
        assert task is not None, "No user creation task found"

    def test_user_task_sets_shell(self, playbook_content):
        """Verify user task sets a shell."""
        task = self._get_user_task(playbook_content)
        if task is None:
            pytest.skip("No user task found")
        user_config = task["ansible.builtin.user"]
        assert "shell" in user_config, (
            "User task should specify a shell"
        )

    def test_user_task_shell_is_valid(self, playbook_content):
        """Verify user shell is a valid shell path."""
        task = self._get_user_task(playbook_content)
        if task is None:
            pytest.skip("No user task found")
        user_config = task["ansible.builtin.user"]
        valid_shells = ["/bin/bash", "/bin/zsh", "/bin/sh", "/usr/bin/zsh"]
        shell = user_config.get("shell", "")
        assert shell in valid_shells, (
            f"User shell '{shell}' is not a recognized shell"
        )

    def test_user_task_adds_to_sudo(self, playbook_content):
        """Verify user is added to sudo group."""
        task = self._get_user_task(playbook_content)
        if task is None:
            pytest.skip("No user task found")
        user_config = task["ansible.builtin.user"]
        groups = user_config.get("groups", "")
        assert "sudo" in groups, (
            "User should be added to 'sudo' group"
        )

    def test_user_task_appends_groups(self, playbook_content):
        """Verify user task appends groups (doesn't replace)."""
        task = self._get_user_task(playbook_content)
        if task is None:
            pytest.skip("No user task found")
        user_config = task["ansible.builtin.user"]
        assert user_config.get("append") is True, (
            "User task should use 'append: yes' to not override groups"
        )

    def test_user_task_uses_become(self, playbook_content):
        """Verify user task uses privilege escalation."""
        task = self._get_user_task(playbook_content)
        if task is None:
            pytest.skip("No user task found")
        # Check at task level or play level
        assert task.get("become") is True, (
            "User task should use 'become: yes' for privilege escalation"
        )


class TestGitTaskModule:
    """Tests for the git clone task."""

    def _get_git_task(self, playbook_content):
        """Extract the git clone task from the playbook."""
        for play in playbook_content:
            if "tasks" not in play:
                continue
            for task in play["tasks"]:
                if task is None:
                    continue
                if "ansible.builtin.git" in task:
                    return task
        return None

    def test_git_task_exists(self, playbook_content):
        """Verify a git clone task exists."""
        task = self._get_git_task(playbook_content)
        assert task is not None, "No git clone task found"

    def test_git_task_uses_loop(self, playbook_content):
        """Verify git task uses loop for repository iteration."""
        task = self._get_git_task(playbook_content)
        if task is None:
            pytest.skip("No git task found")
        assert "loop" in task, (
            "Git task should use 'loop' for iterating repos"
        )

    def test_git_task_references_variable(self, playbook_content):
        """Verify git task references the git_repos variable."""
        task = self._get_git_task(playbook_content)
        if task is None:
            pytest.skip("No git task found")
        loop_var = task.get("loop", "")
        assert "git_repos" in str(loop_var), (
            "Git task loop should reference 'git_repos' variable"
        )

    def test_git_task_has_repo_field(self, playbook_content):
        """Verify git task specifies a repo field."""
        task = self._get_git_task(playbook_content)
        if task is None:
            pytest.skip("No git task found")
        git_config = task["ansible.builtin.git"]
        assert "repo" in git_config, (
            "Git task must specify 'repo' field"
        )

    def test_git_task_has_dest_field(self, playbook_content):
        """Verify git task specifies a dest field."""
        task = self._get_git_task(playbook_content)
        if task is None:
            pytest.skip("No git task found")
        git_config = task["ansible.builtin.git"]
        assert "dest" in git_config, (
            "Git task must specify 'dest' field"
        )

    def test_git_task_has_loop_control(self, playbook_content):
        """Verify git task has loop_control for cleaner output."""
        task = self._get_git_task(playbook_content)
        if task is None:
            pytest.skip("No git task found")
        assert "loop_control" in task, (
            "Git task should have loop_control for cleaner output"
        )


class TestPlaybookBestPractices:
    """Tests for Ansible best practices compliance."""

    def test_become_set_at_play_level(self, playbook_content):
        """Verify privilege escalation is set at play level."""
        for play in playbook_content:
            assert "become" in play, (
                f"Play '{play.get('name')}' should set 'become' "
                f"at the play level"
            )

    def test_no_hardcoded_passwords(self, playbook_content):
        """Verify no hardcoded passwords in playbook."""
        content_str = str(playbook_content)
        password_indicators = ["password:", "passwd:", "secret:"]
        for indicator in password_indicators:
            assert indicator not in content_str.lower(), (
                f"Possible hardcoded password found: '{indicator}'"
            )

    def test_no_shell_module_without_reason(self, playbook_content):
        """Verify shell/command modules are not used when builtin exists."""
        for play in playbook_content:
            if "tasks" not in play:
                continue
            for task in play["tasks"]:
                if task is None:
                    continue
                if "ansible.builtin.shell" in task:
                    # Shell tasks should have a comment or changed_when
                    assert "changed_when" in task or "when" in task, (
                        f"Task '{task.get('name')}' uses shell module "
                        f"without changed_when condition"
                    )


class TestYamlLint:
    """Tests that run yamllint on all YAML files."""

    def test_yamllint_playbook(self, playbook_path):
        """Run yamllint on the playbook file."""
        lint_config = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            ".yamllint.yml"
        )
        result = subprocess.run(
            ["yamllint", "-c", lint_config, playbook_path],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, (
            f"yamllint errors in playbook:\n{result.stdout}"
        )

    def test_yamllint_variables(self, variables_path):
        """Run yamllint on the variables file."""
        lint_config = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            ".yamllint.yml"
        )
        result = subprocess.run(
            ["yamllint", "-c", lint_config, variables_path],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, (
            f"yamllint errors in variables:\n{result.stdout}"
        )
