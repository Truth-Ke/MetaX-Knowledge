"""Multi-vendor decoupling, isolation, and hardware-exclusive scoping tests."""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers as H  # noqa: E402
from metax_knowledge import scope_gate  # noqa: E402
from metax_knowledge.index import build_index  # noqa: E402
from metax_knowledge.lint import lint_repo  # noqa: E402
from metax_knowledge.loader import KnowledgeError, load_governance, load_repo  # noqa: E402
from metax_knowledge.online import unified_search, upsert_entry  # noqa: E402
from metax_knowledge.query import QueryBatch  # noqa: E402
from metax_knowledge.vendors import (  # noqa: E402
    DEFAULT_SHARED_VENDOR,
    HARDWARE_BINDINGS,
    RegistryVendorPlugin,
    VendorKnowledgePlugin,
    all_allowed_vendors,
    dynamic_vendor_anchor_regex,
    exclusive_vendor_for_route,
    load_vendor_plugins,
    load_vendor_registry,
    registered_vendors,
    resolve_card_vendor,
    vendor_for_platform,
    vendor_matches,
)
import knowledge_query as KQ  # noqa: E402


def add_second_vendor(root: Path) -> None:
    """Register a declarative synthetic vendor (acme) in a temp repository's registries."""
    vendors_path = root / "governance/registries/vendors.yaml"
    doc = yaml.safe_load(vendors_path.read_text(encoding="utf-8"))
    doc["vendors"]["acme"] = {
        "display_name": "Acme Accelerator",
        "platforms": ["acme-x1", "acme-x2"],
        "exclusive_domains": ["acme"],
        "exclusive_technologies": ["acmelang"],
        "sdks": [],
        "anchor_tokens": ["acme-x1", "acme-x2", "acmeaccel", "acmex9"],
    }
    vendors_path.write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False), encoding="utf-8")
    values_path = root / "governance/registries/values.yaml"
    values = yaml.safe_load(values_path.read_text(encoding="utf-8"))
    platforms = list(values["platforms"])
    for plat in ("acme-x1", "acme-x2"):
        if plat not in platforms:
            platforms.append(plat)
    values["platforms"] = platforms
    vendors = list(values.get("vendors") or ["metax", "shared"])
    if "acme" not in vendors:
        vendors.append("acme")
    values["vendors"] = vendors
    values_path.write_text(yaml.safe_dump(values, allow_unicode=True, sort_keys=False), encoding="utf-8")


def make_card(*, title, alias, vendor, binding, platforms, card_type="Guide", extra=None):
    fm = H.base_card(
        type=card_type,
        title=title,
        description=f"{title} fixture description",
        aliases=[alias],
        tags=["task.lookup", "topic.model_serving"],
        status="stable",
        platforms=list(platforms),
        vendor=vendor,
        hardware_binding=binding,
        claims=[{
            "id": "c1",
            "kind": "code",
            "section": "说明",
            "scope": {
                "framework": "sglang",
                "branch": "v0522",
                "platforms": list(platforms) if len(platforms) > 1 else platforms[0],
            },
            "evidence": ["env"],
        }],
    )
    if extra:
        fm.update(extra)
    return fm


def cli(root: Path, *args):
    buf, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
        rc = KQ.main(["--knowledge-root", str(root)] + list(args) + ["--json"])
    return rc, json.loads(buf.getvalue())


class VendorRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gov = load_governance(H.ROOT)

    def test_registry_document_and_lookup_helpers(self):
        registry = load_vendor_registry(self.gov)
        self.assertEqual(registry["schema_version"], "metax-knowledge.vendors.v1")
        self.assertEqual(registry["default_vendor"], "metax")
        self.assertEqual(registry["shared_vendor"], "shared")
        self.assertEqual(tuple(registry["hardware_bindings"]), HARDWARE_BINDINGS)
        expected_vendors = {
            "metax", "ascend", "iluvatar", "ppu", "biren",
            "cambricon", "hygon", "nvidia", "kunlun", "enflame",
        }
        self.assertEqual(registered_vendors(self.gov), expected_vendors)
        self.assertEqual(all_allowed_vendors(self.gov), expected_vendors | {"shared"})
        self.assertEqual(vendor_for_platform("c500", self.gov), "metax")
        self.assertEqual(vendor_for_platform(" C600U ", self.gov), "metax")
        self.assertEqual(vendor_for_platform("ascend-910b2", self.gov), "ascend")
        self.assertEqual(vendor_for_platform("nvidia-h100", self.gov), "nvidia")
        self.assertEqual(vendor_for_platform("dcu-bw1000", self.gov), "hygon")
        self.assertIsNone(vendor_for_platform("unknown", self.gov))
        self.assertIsNone(vendor_for_platform("any", self.gov))
        self.assertEqual(exclusive_vendor_for_route("metax", "hardware", self.gov), "metax")
        self.assertEqual(exclusive_vendor_for_route("runtime", "maca", self.gov), "metax")
        self.assertEqual(exclusive_vendor_for_route("kernel", "mctlass", self.gov), "metax")
        self.assertEqual(exclusive_vendor_for_route("kernel", "mctriton", self.gov), "metax")
        self.assertIsNone(exclusive_vendor_for_route("kernel", "shared", self.gov))

    def test_plugin_protocol_anchor_regex_and_scope_matching(self):
        plugins = load_vendor_plugins(self.gov)
        self.assertIn("metax", plugins)
        plugin = plugins["metax"]
        self.assertIsInstance(plugin, RegistryVendorPlugin)
        self.assertIsInstance(plugin, VendorKnowledgePlugin)
        self.assertEqual(plugin.vendor_id, "metax")
        self.assertIn("沐曦", plugin.display_name)
        self.assertTrue(plugin.owns_platform("c550"))
        self.assertFalse(plugin.owns_platform("h100"))
        regex = plugin.anchor_regex()
        for token in ("C500", "mx-smi", "xcore1500", "mctlass", "沐曦"):
            self.assertIsNotNone(regex.search(f"说明 {token} 示例"), token)
        self.assertTrue(plugin.matches_scope("metax", "vendor_specific", "metax"))
        self.assertTrue(plugin.matches_scope("shared", "hardware_agnostic", "metax"))
        self.assertFalse(plugin.matches_scope("shared", "hardware_agnostic", "metax", include_shared=False))
        self.assertFalse(plugin.matches_scope("nvidia", "vendor_specific", "metax"))
        self.assertTrue(dynamic_vendor_anchor_regex(self.gov).search("xcore1000 mcoplib"))

    def test_vendor_matches_strict_cross_vendor_isolation(self):
        self.assertFalse(vendor_matches("metax", "vendor_specific", requested_vendor="nvidia"))
        self.assertFalse(vendor_matches("metax", "vendor_specific", requested_vendor="nvidia", include_shared=True))
        self.assertTrue(vendor_matches("metax", "vendor_specific", requested_vendor="metax"))
        self.assertTrue(vendor_matches("shared", "hardware_agnostic", requested_vendor="metax"))
        self.assertFalse(vendor_matches("shared", "hardware_agnostic", requested_vendor="metax", include_shared=False))
        self.assertTrue(vendor_matches("shared", "hardware_agnostic", requested_vendor="shared"))
        self.assertFalse(vendor_matches("metax", "vendor_specific", requested_vendor="shared"))
        self.assertFalse(vendor_matches("metax", "vendor_specific", hardware_binding_filter="hardware_agnostic"))
        self.assertTrue(vendor_matches("metax", "vendor_specific", hardware_binding_filter="vendor_specific"))

    def test_resolve_card_vendor_explicit_and_fallback_paths(self):
        self.assertEqual(
            resolve_card_vendor({"vendor": "metax"}, domain="inference", technology="shared", gov=self.gov),
            {"vendor": "metax", "hardware_binding": "vendor_specific"},
        )
        self.assertEqual(
            resolve_card_vendor({"vendor": "shared"}, domain="inference", technology="shared", gov=self.gov),
            {"vendor": "shared", "hardware_binding": "hardware_agnostic"},
        )
        self.assertEqual(
            resolve_card_vendor({"vendor": "shared", "hardware_binding": "vendor_specific"}, gov=self.gov),
            {"vendor": "shared", "hardware_binding": "vendor_specific"},
        )
        self.assertEqual(
            resolve_card_vendor({"hardware_binding": "hardware_agnostic", "vendor": "metax"}, gov=self.gov),
            {"vendor": "metax", "hardware_binding": "hardware_agnostic"},
        )
        # Deterministic fallbacks for legacy cards without explicit vendor fields.
        self.assertEqual(
            resolve_card_vendor({}, domain="kernel", technology="mctlass", gov=self.gov),
            {"vendor": "metax", "hardware_binding": "vendor_specific"},
        )
        self.assertEqual(
            resolve_card_vendor({"platforms": ["c550"]}, domain="inference", technology="shared", gov=self.gov),
            {"vendor": "metax", "hardware_binding": "vendor_specific"},
        )
        self.assertEqual(
            resolve_card_vendor(
                {"platforms": ["unknown"], "claims": [{"scope": {"platforms": ["c500"]}}]},
                domain="inference", technology="shared", gov=self.gov,
            ),
            {"vendor": "metax", "hardware_binding": "vendor_specific"},
        )
        self.assertEqual(
            resolve_card_vendor({"platforms": ["unknown"]}, domain="inference", technology="shared", gov=self.gov),
            {"vendor": "shared", "hardware_binding": "hardware_agnostic"},
        )

    def test_all_repo_cards_explicitly_classified_and_routes_exclusive(self):
        repo = load_repo(H.ROOT)
        active = [c for c in repo.cards if c["fm"].get("status") in ("stable", "draft")]
        self.assertGreaterEqual(len(active), 556)
        allowed_vendors = all_allowed_vendors(repo.gov)
        for card in active:
            fm = card["fm"]
            self.assertIn(fm.get("vendor"), allowed_vendors, card["id"])
            self.assertIn(fm.get("hardware_binding"), HARDWARE_BINDINGS, card["id"])
        exclusive_prefixes = (
            "knowledge/metax/hardware/",
            "knowledge/metax/maca/",
            "knowledge/runtime/maca/",
            "knowledge/kernel/mctlass/",
            "knowledge/kernel/mctriton/",
        )
        for card in repo.cards:
            if card["rel_path"].startswith(exclusive_prefixes):
                self.assertEqual(card["fm"].get("vendor"), "metax", card["id"])
                self.assertEqual(card["fm"].get("hardware_binding"), "vendor_specific", card["id"])
        by_id = repo.cards_by_id
        for cid in (
            "kernel/shared/guides/precision-guard",
            "kernel/shared/optimizations/divmodfast",
            "inference/sglang/concepts/lora-drainer/lora-drainer",
            "inference/sglang/guides/queue-policy/priority-policies",
            "inference/vllm/guides/torch-compile",
            "inference/models/concepts/model-pr-optimization-history",
            "inference/models/optimizations/deepseek-family-history",
        ):
            self.assertEqual(by_id[cid]["fm"].get("vendor"), "shared", cid)
            self.assertEqual(by_id[cid]["fm"].get("hardware_binding"), "hardware_agnostic", cid)
        for cid in (
            "kernel/shared/operators/grouped-gemm",
            "inference/sglang/guides/torch-compile",
            "inference/vllm/guides/platform-hooks/platform-config",
            "inference/models/guides/qwen3-5-vllm-metax",
            "inference/shared/guides/lmcache-metax-adaptation-and-build",
            "inference/shared/concepts/roofline-and-arithmetic-intensity",
        ):
            self.assertEqual(by_id[cid]["fm"].get("vendor"), "metax", cid)
            self.assertEqual(by_id[cid]["fm"].get("hardware_binding"), "vendor_specific", cid)
        vendor_errors = [
            e for e in lint_repo(H.ROOT)
            if e["code"].startswith("vendor.") or e["field"].startswith("vendor") or "scope.vendor" in e["field"]
        ]
        self.assertEqual(vendor_errors, [])

    def test_live_repo_ten_vendor_isolation_and_zero_cross_leak(self):
        """Real 10-vendor catalog: each vendor/platform isolates cleanly with zero cross-vendor leak."""
        with QueryBatch(H.ROOT) as batch:
            discovered = batch.discover({"status": "all"})
            expected = {
                "metax", "ascend", "iluvatar", "ppu", "biren",
                "cambricon", "hygon", "nvidia", "kunlun", "enflame", "shared",
            }
            self.assertTrue(expected.issubset(set(discovered["vendors"])), discovered["vendors"])

            # Default search without --vendor/--platform defaults to metax (+ shared) and blocks all 9 foreign vendors.
            for q in ("Ascend 950PR aclblas_chemm", "SM100 TMEM 128 lane", "gfx936 flash grouped moe", "Enflame S60 DSM 1572352"):
                res_def = batch.search({"query": q, "status": "all"}, limit=10)
                self.assertEqual(res_def["effective_vendor"], "metax")
                self.assertTrue(
                    all(h["vendor"] in ("metax", "shared") for h in res_def["hits"]),
                    (q, [(h["id"], h["vendor"]) for h in res_def["hits"]]),
                )

            # MetaX C500 query must never return any foreign vendor card or foreign draft_hints.
            for q in ("Ascend 950 UB", "SM100 TMEM 128 lane", "gfx936 flash grouped moe", "Enflame S60 DSM"):
                res_all = batch.search({"query": q, "platform": "c500", "status": "all"}, limit=10)
                self.assertTrue(
                    all(h["vendor"] in ("metax", "shared") for h in res_all["hits"]),
                    (q, [(h["id"], h["vendor"]) for h in res_all["hits"]]),
                )
                res_stable = batch.search({"query": q, "platform": "c500", "status": "stable"}, limit=10)
                self.assertEqual(res_stable["hits"], [], (q, res_stable["hits"]))
                self.assertEqual(res_stable["draft_hints"], [], (q, res_stable["draft_hints"]))

            # Each newly integrated vendor hits its own cards with zero foreign vendor_specific leak.
            probes = [
                ("ascend", "ascend-910c", "flash_attention 余弦 1.000015", "kernel/shared/optimizations/ascend-a3-and-950-notes"),
                ("nvidia", "nvidia-b200", "SM100 TMEM 128 lane 512", "nvidia/hardware/guides/sm100-b200-tmem-tma-and-ncu"),
                ("hygon", "dcu-bw1000", "gfx936 flash grouped moe Triton 3.6", "kernel/shared/optimizations/dcu-bw1000-gfx936-grouped-moe-tiling"),
                ("enflame", "enflame-s60", "S60 DSM 1572352", "enflame/hardware/guides/s60-dsm-budget-and-kernel-patterns"),
                ("cambricon", "cambricon-mlu590", "MLU590 三维归约 原子", "cambricon/hardware/guides/mlu590-memory-and-execution-patterns"),
                ("iluvatar", "iluvatar-bi-v150", "BI-V150 CoreX 算子构建探针", "kernel/shared/guides/iluvatar-bi-v150-llm-operator-build-probes"),
                ("ppu", "ppu-zw810e", "ZW810E MLA YaRN RoPE", "kernel/shared/optimizations/ppu-zw810e-operator-notes"),
                ("biren", "biren-br106m", "BR106M MoE rank TP4 设备映射", "inference/vllm/guides/biren-br106m-serving-tuning-and-topology"),
                ("kunlun", "kunlun-p800", "Kunlun P800 vLLM Qwen3", "inference/vllm/guides/kunlun-p800-vllm-porting-and-tuning"),
            ]
            for vendor, plat, query, expected_id in probes:
                res = batch.search({"query": query, "platform": plat, "status": "all"}, limit=10)
                hit_ids = [h["id"] for h in res["hits"]]
                self.assertIn(expected_id, hit_ids[:3], (vendor, plat, query, hit_ids[:5]))
                for h in res["hits"]:
                    self.assertIn(h["vendor"], (vendor, "shared"), (vendor, h["id"], h["vendor"]))
                only = batch.search({"query": query, "vendor": vendor, "vendor_only": True, "status": "draft"}, limit=10)
                self.assertTrue(all(h["vendor"] == vendor and h["hardware_binding"] == "vendor_specific" for h in only["hits"]))
                self.assertIn(expected_id, [h["id"] for h in only["hits"][:3]], (vendor, only["hits"][:3]))


class SecondVendorIsolationTests(unittest.TestCase):
    METAX_ID = "inference/sglang/guides/metax-any-claim"
    SHARED_ID = "inference/sglang/guides/shared-any-claim"
    ACME_ID = "inference/sglang/guides/acme-x1-card"
    CAP_ID = "inference/sglang/capabilities/metax-vendor-capability"

    @classmethod
    def setUpClass(cls):
        cls._td = tempfile.TemporaryDirectory()
        base = Path(cls._td.name)
        cls.root = H.synthetic_repo(base / "repo")
        add_second_vendor(cls.root)
        H.write_card(
            cls.root, f"knowledge/{cls.METAX_ID}.md",
            make_card(
                title="vendortok MetaX C500 card", alias="vendortok-metax",
                vendor="metax", binding="vendor_specific", platforms=["any"],
            ),
            "## 说明\n\nvendortok metax body.\n",
        )
        H.write_card(
            cls.root, f"knowledge/{cls.SHARED_ID}.md",
            make_card(
                title="vendortok shared serving card", alias="vendortok-shared",
                vendor="shared", binding="hardware_agnostic", platforms=["any"],
            ),
            "## 说明\n\nvendortok shared body.\n",
        )
        H.write_card(
            cls.root, f"knowledge/{cls.ACME_ID}.md",
            make_card(
                title="vendortok Acme X1 card", alias="vendortok-acme",
                vendor="acme", binding="vendor_specific", platforms=["acme-x1"],
            ),
            "## 说明\n\nvendortok acme body.\n",
        )
        H.write_card(
            cls.root, f"knowledge/{cls.CAP_ID}.md",
            make_card(
                title="vendortok MetaX capacity card", alias="vendortok-cap",
                vendor="metax", binding="vendor_specific", platforms=["any"],
                card_type="Capability", extra={"support_status": "supported", "public_api": ["VENDOR_CAP"]},
            ),
            "## 说明\n\nvendortok capability body.\n",
        )
        H.sync(cls.root)
        build_index(cls.root)
        cls.home = base / "home"
        cls.online_ids = {}
        for key, title, platform in (
            ("metax", "vendortok metax online", "c500"),
            ("acme", "vendortok acme online", "acme-x1"),
            ("shared", "vendortok shared online", None),
        ):
            entry = upsert_entry(
                knowledge_key=f"inference:vendor:{key}",
                comparison_id=f"cmp-{key}",
                domain="inference",
                technology="sglang",
                contribution_kind="observation",
                title=title,
                observed_fact=f"vendortok observed on {platform or 'any'}",
                platform=platform,
                framework="sglang",
                branch="v0522",
                evidence_refs=[{"kind": "artifact", "rel_path": "sources/evidence/demo.md"}],
                source_event_ids=[f"evt-{key}"],
                knowledge_home=cls.home,
            )
            cls.online_ids[key] = entry["entry_id"]

    @classmethod
    def tearDownClass(cls):
        cls._td.cleanup()

    def _hits(self, filters):
        with QueryBatch(self.root) as batch:
            return batch.search({**filters, "status": "stable"}, limit=20)["hits"]

    def test_vendor_platform_and_binding_filters_isolate_other_vendor(self):
        # Default query (without --vendor/--platform) defaults to primary vendor 'metax' (+ shared).
        default_hits = self._hits({"query": "vendortok"})
        self.assertEqual({h["id"] for h in default_hits}, {self.METAX_ID, self.SHARED_ID, self.CAP_ID})
        self.assertTrue(all(h["vendor"] in ("metax", "shared") for h in default_hits))
        for hit in default_hits:
            self.assertIn("vendor", hit)
            self.assertIn("hardware_binding", hit)
        # Explicit --vendor all returns every vendor.
        all_hits = self._hits({"query": "vendortok", "vendor": "all"})
        self.assertEqual(len(all_hits), 4)
        acme = self._hits({"query": "vendortok", "vendor": "acme"})
        self.assertEqual({h["id"] for h in acme}, {self.ACME_ID, self.SHARED_ID})
        self.assertTrue(all(h["vendor"] != "metax" for h in acme))
        by_platform = self._hits({"query": "vendortok", "platform": "acme-x1"})
        self.assertEqual({h["id"] for h in by_platform}, {self.ACME_ID, self.SHARED_ID})
        metax_only = self._hits({"query": "vendortok", "vendor": "metax", "vendor_only": True})
        self.assertEqual({h["id"] for h in metax_only}, {self.METAX_ID, self.CAP_ID})
        self.assertTrue(all(h["hardware_binding"] == "vendor_specific" for h in metax_only))
        vendor_specific_default = self._hits({"query": "vendortok", "hardware_binding": "vendor_specific"})
        self.assertEqual({h["id"] for h in vendor_specific_default}, {self.METAX_ID, self.CAP_ID})
        vendor_specific_all = self._hits({"query": "vendortok", "vendor": "all", "hardware_binding": "vendor_specific"})
        self.assertEqual({h["id"] for h in vendor_specific_all}, {self.METAX_ID, self.CAP_ID, self.ACME_ID})
        agnostic = self._hits({"query": "vendortok", "hardware_binding": "hardware_agnostic"})
        self.assertEqual({h["id"] for h in agnostic}, {self.SHARED_ID})
        shared_vendor = self._hits({"query": "vendortok", "vendor": "shared"})
        self.assertEqual({h["id"] for h in shared_vendor}, {self.SHARED_ID})

    def test_query_with_vendor_only_filter_and_cli_validation(self):
        with QueryBatch(self.root) as batch:
            just_vendor = batch.search({"vendor": "acme", "status": "stable"}, limit=20)
            self.assertEqual({h["id"] for h in just_vendor["hits"]}, {self.ACME_ID, self.SHARED_ID})
            read_row = batch.read(self.METAX_ID, status="stable")
            self.assertEqual(read_row["vendor"], "metax")
            self.assertEqual(read_row["hardware_binding"], "vendor_specific")
            discovered = batch.discover({"status": "stable"})
            self.assertEqual(discovered["vendors"], {"metax": 2, "acme": 1, "shared": 1})
            self.assertEqual(discovered["hardware_bindings"], {"hardware_agnostic": 1, "vendor_specific": 3})
            matrix = batch.discover({"status": "stable"})  # sanity: filtered discover still works
            self.assertEqual(matrix["cards"], 4)
        rc, data = cli(self.root, "matrix", "--status", "stable", "--json")
        self.assertEqual(rc, 0)
        row = next(r for r in data["data"]["rows"] if r["id"] == self.CAP_ID)
        self.assertEqual(row["vendor"], "metax")
        self.assertEqual(row["hardware_binding"], "vendor_specific")
        rc, data = cli(self.root, "matrix", "--status", "stable", "--vendor", "acme", "--json")
        self.assertEqual(rc, 0)
        self.assertEqual(data["data"]["rows"], [])
        rc, data = cli(self.root, "search", "--vendor", "unregistered_vendor_xyz", "--json")
        self.assertEqual(rc, 2)
        self.assertEqual(data["error"]["code"], "arg.unknown_vendor")
        rc, data = cli(self.root, "search", "--hardware-binding", "soft", "--json")
        self.assertEqual(rc, 2)
        self.assertEqual(data["error"]["code"], "arg.unknown_hardware_binding")

    def test_unified_search_forwarding_and_online_platform_inference(self):
        base_kwargs = dict(
            query="vendortok", include_offline=True, include_online=True,
            knowledge_home=self.home, limit=20,
        )
        # Default unified_search (no vendor/platform) defaults to metax (+ shared) both offline and online.
        default_result = unified_search(self.root, **base_kwargs)
        self.assertEqual({h["id"] for h in default_result["offline"]}, {self.METAX_ID, self.SHARED_ID, self.CAP_ID})
        self.assertEqual({h["entry_id"] for h in default_result["online"]}, {self.online_ids["metax"], self.online_ids["shared"]})

        # Explicit vendor="all" returns all vendors offline and online.
        all_result = unified_search(self.root, vendor="all", **base_kwargs)
        self.assertEqual({h["id"] for h in all_result["offline"]}, {self.METAX_ID, self.SHARED_ID, self.ACME_ID, self.CAP_ID})
        self.assertEqual({h["entry_id"] for h in all_result["online"]}, set(self.online_ids.values()))

        acme = unified_search(self.root, vendor="acme", **base_kwargs)
        self.assertEqual({h["id"] for h in acme["offline"]}, {self.ACME_ID, self.SHARED_ID})
        self.assertEqual(
            {h["entry_id"] for h in acme["online"]},
            {self.online_ids["acme"], self.online_ids["shared"]},
        )

        c500 = unified_search(self.root, platform="c500", **base_kwargs)
        self.assertEqual({h["id"] for h in c500["offline"]}, {self.METAX_ID, self.SHARED_ID, self.CAP_ID})
        self.assertEqual(
            {h["entry_id"] for h in c500["online"]},
            {self.online_ids["metax"], self.online_ids["shared"]},
        )

        metax_only = unified_search(self.root, vendor="metax", vendor_only=True, **base_kwargs)
        self.assertEqual({h["id"] for h in metax_only["offline"]}, {self.METAX_ID, self.CAP_ID})
        self.assertEqual({h["entry_id"] for h in metax_only["online"]}, {self.online_ids["metax"]})

        vendor_specific = unified_search(self.root, vendor="all", hardware_binding="vendor_specific", **base_kwargs)
        self.assertEqual(
            {h["id"] for h in vendor_specific["offline"]},
            {self.METAX_ID, self.CAP_ID, self.ACME_ID},
        )
        self.assertEqual(
            {h["entry_id"] for h in vendor_specific["online"]},
            {self.online_ids["metax"], self.online_ids["acme"]},
        )

        with self.assertRaises(KnowledgeError) as ctx:
            unified_search(self.root, vendor="unknownvendor", **base_kwargs)
        self.assertEqual(ctx.exception.code, "arg.unknown_vendor")
        self.assertEqual(ctx.exception.exit_code, 2)
        with self.assertRaises(KnowledgeError) as ctx:
            unified_search(self.root, hardware_binding="bad", **base_kwargs)
        self.assertEqual(ctx.exception.code, "arg.unknown_hardware_binding")
        self.assertEqual(ctx.exception.exit_code, 2)


class VendorLintAndScopeGateTests(unittest.TestCase):
    def test_lint_detects_vendor_binding_mismatch_and_unknown_vendor(self):
        with tempfile.TemporaryDirectory() as td:
            root = H.synthetic_repo(Path(td) / "repo")
            add_second_vendor(root)
            cards = {
                "knowledge/metax/hardware/guides/bad-shared-route.md": make_card(
                    title="shared on exclusive route", alias="bad-shared-route",
                    vendor="shared", binding="hardware_agnostic", platforms=["c500"],
                ),
                "knowledge/kernel/shared/guides/bad-shared-c500.md": make_card(
                    title="shared with c500 platform", alias="bad-shared-c500",
                    vendor="shared", binding="hardware_agnostic", platforms=["c500"],
                ),
                "knowledge/inference/sglang/guides/bad-binding-pair.md": make_card(
                    title="shared vendor specific binding", alias="bad-binding-pair",
                    vendor="shared", binding="vendor_specific", platforms=["unknown"],
                ),
                "knowledge/inference/sglang/guides/bad-agnostic-metax.md": make_card(
                    title="metax hardware agnostic", alias="bad-agnostic-metax",
                    vendor="metax", binding="hardware_agnostic", platforms=["unknown"],
                ),
                "knowledge/inference/sglang/guides/bad-unknown-vendor.md": make_card(
                    title="unknown vendor card", alias="bad-unknown-vendor",
                    vendor="unregistered_vendor_xyz", binding="vendor_specific", platforms=["unknown"],
                ),
            }
            claim_vendor_fm = make_card(
                title="unknown claim scope vendor", alias="bad-claim-vendor",
                vendor="metax", binding="vendor_specific", platforms=["unknown"],
            )
            claim_vendor_fm["claims"][0]["scope"]["vendor"] = "bogus"
            cards["knowledge/inference/sglang/guides/bad-claim-vendor.md"] = claim_vendor_fm
            for rel, fm in cards.items():
                fm["status"] = "draft"
                H.write_card(root, rel, fm, "## 说明\n\ndraft body.\n")
            H.sync(root)
            errors = lint_repo(root)
            by_path = {}
            for e in errors:
                by_path.setdefault(e["path"], []).append(e)
            for rel in (
                "knowledge/metax/hardware/guides/bad-shared-route.md",
                "knowledge/kernel/shared/guides/bad-shared-c500.md",
                "knowledge/inference/sglang/guides/bad-binding-pair.md",
                "knowledge/inference/sglang/guides/bad-agnostic-metax.md",
            ):
                self.assertIn(
                    "vendor.binding_mismatch",
                    [e["code"] for e in by_path.get(rel, [])],
                    (rel, by_path.get(rel)),
                )
            self.assertTrue(any(
                e["code"] == "registry.value" and e["field"] == "vendor"
                for e in by_path.get("knowledge/inference/sglang/guides/bad-unknown-vendor.md", [])
            ))
            self.assertTrue(any(
                e["code"] == "registry.value" and e["field"] == "claims[0].scope.vendor"
                for e in by_path.get("knowledge/inference/sglang/guides/bad-claim-vendor.md", [])
            ))

    def test_scope_gate_dynamic_vendor_registration_and_metax_dossier_rejection(self):
        with tempfile.TemporaryDirectory() as td:
            root = H.synthetic_repo(Path(td) / "repo")
            add_second_vendor(root)
            gov = load_governance(root)
            card_fm = {
                "type": "Guide",
                "title": "Acme acme-x1 / acmex9 accelerator card",
                "description": "acmex9 acme-x1 exclusive engineering notes",
                "status": "stable",
                "vendor": "acme",
                "hardware_binding": "vendor_specific",
                "platforms": ["acme-x1"],
            }
            body = "## 说明\n\nacmebench acme-x1 acmex9 workflow.\n"
            self.assertIsNone(scope_gate.IN_SCOPE_ANCHOR_RE.search(card_fm["title"] + "\n" + body))
            result = scope_gate.evaluate_card_scope(
                card_fm, body, "knowledge/acme/guides/demo.md", gov=gov,
            )
            self.assertTrue(result["ok"], result["violations"])
            self.assertIsNotNone(dynamic_vendor_anchor_regex(gov).search(body))
            # Foreign multi-chip dossier explicitly tagged metax is still rejected.
            dossier = {
                "type": "Guide",
                "title": "H200 与 昇腾 910 多芯片经验汇总",
                "description": "H200 与 昇腾 910 调优笔记",
                "status": "draft",
                "vendor": "metax",
                "hardware_binding": "vendor_specific",
                "platforms": ["unknown"],
            }
            rejected = scope_gate.evaluate_card_scope(
                dossier, "## 说明\n\nH200 与 昇腾 910 资料。\n",
                "knowledge/inference/shared/guides/dossier.md", gov=gov,
            )
            self.assertFalse(rejected["ok"])
            self.assertIn(
                "unrelated_domain.non_metax_vendor_dossier",
                [v["rule"] for v in rejected["violations"]],
            )
            # scan_repo_scope passes the repository governance into the gate.
            acme_rel = "knowledge/inference/sglang/guides/acme-registered.md"
            acme_fm = make_card(
                title="Acme acme-x1 acmex9 registered card", alias="acme-registered",
                vendor="acme", binding="vendor_specific", platforms=["acme-x1"],
            )
            acme_fm["tags"] = ["task.lookup"]
            H.write_card(root, acme_rel, acme_fm, "## 说明\n\nacmebench acme-x1 acmex9.\n")
            scan = scope_gate.scan_repo_scope(root)
            self.assertTrue(scan["ok"], scan["failures"])
            self.assertEqual(scan["checked"], 1)


if __name__ == "__main__":
    unittest.main()
