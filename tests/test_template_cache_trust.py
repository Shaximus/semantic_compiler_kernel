"""The template sidecar cache is loaded without schema validation, so it is trusted like code.

These tests pin who may supply it. Before this change the cache lived directly in the
shared temp directory under a predictable name and was accepted from any owner, so
another local user could replace every domain template (see docs/PRODUCTION_READINESS.md).
"""

from __future__ import annotations

import json
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from semantic_compiler.expansion.registry import loader
from semantic_compiler.expansion.registry.loader import TEMPLATE_DIR, load_templates

POSIX = hasattr(os, "getuid")
PLANTED = "PLANTED BY ANOTHER USER"


@unittest.skipUnless(POSIX, "ownership checks need a POSIX platform")
class TemplateCacheTrustTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.cache_dir = Path(self._tmp.name) / "cache"
        patcher = mock.patch.dict(os.environ, {"SEMANTIC_COMPILER_CACHE_DIR": str(self.cache_dir)})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(loader._MEM_CACHE.clear)
        loader._MEM_CACHE.clear()
        self.honest = load_templates()
        self.cache_path = loader._sidecar_cache_path(TEMPLATE_DIR.resolve())
        self.victim = sorted(self.honest)[0]

    def _planted_payload(self) -> str:
        payload = json.loads(self.cache_path.read_text(encoding="utf-8"))
        payload["templates"][self.victim]["description"] = PLANTED
        return json.dumps(payload)

    def _fresh_load(self):
        loader._MEM_CACHE.clear()
        return load_templates()

    def test_the_cache_this_process_wrote_is_private_and_reused(self) -> None:
        mode = stat.S_IMODE(os.stat(self.cache_path).st_mode)
        self.assertEqual(mode & 0o077, 0, "cache file must not be readable or writable by others")
        loader._MEM_CACHE.clear()
        with mock.patch.object(loader.yaml, "safe_load", side_effect=AssertionError("YAML reparsed")):
            self.assertEqual(load_templates().keys(), self.honest.keys())

    def test_world_writable_cache_file_is_ignored(self) -> None:
        self.cache_path.write_text(self._planted_payload(), encoding="utf-8")
        os.chmod(self.cache_path, 0o666)
        self.assertEqual(self._fresh_load()[self.victim].description, self.honest[self.victim].description)

    def test_cache_file_owned_by_another_user_is_ignored(self) -> None:
        self.cache_path.write_text(self._planted_payload(), encoding="utf-8")
        os.chmod(self.cache_path, 0o600)
        if os.geteuid() == 0:
            os.chown(self.cache_path, 65534, 65534)
            got = self._fresh_load()
        else:
            # Without privileges the file cannot be given away, so move this process instead.
            with mock.patch.object(os, "getuid", return_value=os.getuid() + 4242):
                got = self._fresh_load()
        self.assertEqual(got[self.victim].description, self.honest[self.victim].description)

    def test_symlinked_cache_file_is_not_followed(self) -> None:
        elsewhere = Path(self._tmp.name) / "elsewhere.json"
        elsewhere.write_text(self._planted_payload(), encoding="utf-8")
        os.chmod(elsewhere, 0o600)
        self.cache_path.unlink()
        os.symlink(elsewhere, self.cache_path)
        self.assertEqual(self._fresh_load()[self.victim].description, self.honest[self.victim].description)


@unittest.skipUnless(POSIX, "ownership checks need a POSIX platform")
class DefaultCacheLocationTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.shared = Path(self._tmp.name) / "shared_tmp"
        self.shared.mkdir()
        os.chmod(self.shared, 0o1777)
        env = mock.patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("SEMANTIC_COMPILER_CACHE_DIR", None)
        tmpdir = mock.patch.object(loader.tempfile, "gettempdir", return_value=str(self.shared))
        tmpdir.start()
        self.addCleanup(tmpdir.stop)
        self.addCleanup(loader._MEM_CACHE.clear)
        loader._MEM_CACHE.clear()
        self.private = self.shared / f"semantic_compiler_cache_{os.getuid()}"

    def test_default_cache_directory_is_private_to_the_user(self) -> None:
        root = loader._sidecar_cache_root()
        self.assertEqual(root, self.private)
        st = os.lstat(root)
        self.assertTrue(stat.S_ISDIR(st.st_mode))
        self.assertEqual(st.st_uid, os.getuid())
        self.assertEqual(stat.S_IMODE(st.st_mode), 0o700)

    def test_nothing_is_written_directly_into_the_shared_directory(self) -> None:
        load_templates()
        self.assertEqual([p.name for p in self.shared.iterdir()], [self.private.name])

    def test_a_preexisting_symlink_in_place_of_the_cache_directory_is_refused(self) -> None:
        target = Path(self._tmp.name) / "attacker_controlled"
        target.mkdir()
        os.symlink(target, self.private)
        with self.assertRaises(OSError):
            loader._sidecar_cache_root()
        self.assertTrue(load_templates(), "loading must still work, without a persistent cache")
        self.assertEqual(list(target.iterdir()), [])

    def test_a_loosened_directory_this_user_owns_is_tightened(self) -> None:
        self.private.mkdir()
        os.chmod(self.private, 0o777)
        loader._sidecar_cache_root()
        self.assertEqual(stat.S_IMODE(os.lstat(self.private).st_mode), 0o700)


if __name__ == "__main__":
    unittest.main()
