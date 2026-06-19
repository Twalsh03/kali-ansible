"""Shared fixtures for kali-ansible unit tests."""

import os

import pytest
import yaml

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAYBOOK_DIR = os.path.join(REPO_ROOT, "kali-ansible-playbook-main")


@pytest.fixture
def playbook_dir():
    """Return the path to the playbook directory."""
    return PLAYBOOK_DIR


@pytest.fixture
def playbook_path():
    """Return the path to the main playbook file."""
    return os.path.join(PLAYBOOK_DIR, "playbook.yml")


@pytest.fixture
def playbook_content(playbook_path):
    """Load and return the parsed playbook YAML."""
    with open(playbook_path, "r") as f:
        return yaml.safe_load(f)


@pytest.fixture
def variables_path():
    """Return the path to the group variables file."""
    return os.path.join(PLAYBOOK_DIR, "group_vars", "localhost", "main.yml")


@pytest.fixture
def variables_content(variables_path):
    """Load and return the parsed variables YAML."""
    with open(variables_path, "r") as f:
        return yaml.safe_load(f)


@pytest.fixture
def inventory_path():
    """Return the path to the inventory file."""
    return os.path.join(PLAYBOOK_DIR, "ansible", "local.ini")
