"""Unit tests for Ansible inventory configuration."""

import configparser
import os

import pytest


class TestInventoryFile:
    """Tests for the inventory file structure and content."""

    def test_inventory_file_exists(self, inventory_path):
        """Verify the inventory file exists."""
        assert os.path.isfile(inventory_path), (
            f"Inventory file not found at {inventory_path}"
        )

    def test_inventory_not_empty(self, inventory_path):
        """Verify the inventory file is not empty."""
        assert os.path.getsize(inventory_path) > 0, (
            "Inventory file is empty"
        )

    def test_inventory_parseable(self, inventory_path):
        """Verify the inventory file is parseable as INI format."""
        config = configparser.ConfigParser(allow_no_value=True)
        try:
            config.read(inventory_path)
        except configparser.Error as e:
            pytest.fail(f"Inventory file is not valid INI: {e}")

    def test_inventory_has_localhost_group(self, inventory_path):
        """Verify the inventory has a [localhost] group."""
        config = configparser.ConfigParser(allow_no_value=True)
        config.read(inventory_path)
        assert "localhost" in config.sections(), (
            f"Inventory missing [localhost] group. "
            f"Found sections: {config.sections()}"
        )

    def test_inventory_localhost_has_host(self, inventory_path):
        """Verify the localhost group has at least one host entry."""
        config = configparser.ConfigParser(allow_no_value=True)
        config.read(inventory_path)
        localhost_items = dict(config.items("localhost"))
        assert len(localhost_items) > 0, (
            "[localhost] group has no host entries"
        )

    def test_inventory_uses_local_connection(self, inventory_path):
        """Verify localhost uses local connection."""
        with open(inventory_path, "r") as f:
            content = f.read()
        assert "ansible_connection=local" in content, (
            "localhost should use ansible_connection=local"
        )

    def test_inventory_has_loopback_address(self, inventory_path):
        """Verify inventory references 127.0.0.1 for localhost."""
        with open(inventory_path, "r") as f:
            content = f.read()
        assert "127.0.0.1" in content, (
            "Inventory should reference 127.0.0.1 for localhost"
        )

    def test_ansible_directory_exists(self, playbook_dir):
        """Verify the ansible directory exists."""
        ansible_dir = os.path.join(playbook_dir, "ansible")
        assert os.path.isdir(ansible_dir), (
            "ansible/ directory missing from playbook"
        )
