#!/usr/bin/env python3
"""
Day 16 - Track B: Rare Scenario Retrieval from Description
Group: A-017 (AI Phuong Hoang)

Pipeline:
1. Load MS COCO val2017 annotations (instances_val2017.json & captions_val2017.json).
2. Filter images with valid Creative Commons / Public Domain licenses and lock a deterministic
   pool of N=1500 images using seed=42 (split_rule: lock pool prior to retrieval).
3. Download the 1500 pool images from official COCO servers and compute SHA-256 checksums.
4. Run Baseline retrieval: COCO object-category metadata filtering (person + horse co-occurrence,
   ranked deterministically by bounding-box spatial interaction score).
5. Run Proposed retrieval: Multimodal semantic search with CLIP (openai/clip-vit-base-patch32)
   using normalized image-text cosine similarity on the locked 1500-image pool.
6. Save retrieval rankings, scores, and metadata to B/data/retrieval_results.json and generate
   B/data_manifest.csv.
"""

import argparse
import concurrent.futures
import csv
import hashlib
import json
import os
import random
import sys
import time
from pathlib import Path
from typing import Dict, List, Tuple

os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("USE_TORCH", "1")

import numpy as np
import requests
import torch
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
ANNOT_DIR = DATA_DIR / "annotations"
IMG_DIR = DATA_DIR / "images"
CACHE_DIR = DATA_DIR / "cache"

POOL_SIZE = 1500
POOL_SEED = 42
TOP_K = 10
CLIP_MODEL_ID = "openai/clip-vit-base-patch32"

# Licenses in COCO val2017 that permit unmodified academic redistribution with attribution
SHARE_ALLOWED_LICENSE_IDS = {4, 5, 7, 8}

LICENSE_SHORT_NAMES = {
    1: "CC BY-NC-SA 2.0",
    2: "CC BY-NC 2.0",
    3: "CC BY-NC-ND 2.0",
    4: "CC BY 2.0",
    5: "CC BY-SA 2.0",
    6: "CC BY-ND 2.0",
    7: "Flickr Commons (No known copyright restrictions)",
    8: "US Government Work (Public Domain)",
}

# Scenario prompts for CLIP multimodal semantic retrieval (deterministic ensemble)
PROPOSED_PROMPTS = [
    "a photo of a person riding a horse on a sandy beach near the ocean waves",
    "horseback riding along the seashore with sand and ocean water",
    "people riding horses on the beach by the sea",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return f"sha256:{h.hexdigest()}"


def select_locked_pool(instances_data: dict, pool_size: int = POOL_SIZE, seed: int = POOL_SEED) -> Tuple[List[dict], List[dict]]:
    """Filter valid licensed images and deterministically sample pool_size images with fixed seed."""
    valid_license_ids = {lic["id"] for lic in instances_data["licenses"] if lic.get("id") in LICENSE_SHORT_NAMES}
    eligible = []
    excluded = []
    for img in sorted(instances_data["images"], key=lambda x: x["id"]):
        if img.get("license") in valid_license_ids and img.get("coco_url"):
            eligible.append(img)
        else:
            excluded.append(img)

    rng = random.Random(seed)
    sampled = rng.sample(eligible, pool_size)
    sampled.sort(key=lambda x: x["id"])
    return sampled, excluded


from requests.adapters import HTTPAdapter

_THREAD_SESSION = None


def get_http_session() -> requests.Session:
    global _THREAD_SESSION
    if _THREAD_SESSION is None:
        s = requests.Session()
        adapter = HTTPAdapter(pool_connections=32, pool_maxsize=32)
        s.mount("http://", adapter)
        s.mount("https://", adapter)
        _THREAD_SESSION = s
    return _THREAD_SESSION


def download_one_image(img_meta: dict, retries: int = 3) -> Tuple[int, Path, str]:
    img_id = img_meta["id"]
    out_path = IMG_DIR / img_meta["file_name"]
    if out_path.exists() and out_path.stat().st_size > 0:
        return img_id, out_path, sha256_file(out_path)

    url = img_meta["coco_url"]
    session = get_http_session()
    last_err = None
    for attempt in range(retries):
        try:
            resp = session.get(url, timeout=20)
            resp.raise_for_status()
            out_path.write_bytes(resp.content)
            return img_id, out_path, sha256_file(out_path)
        except Exception as exc:
            last_err = exc
            time.sleep(0.5 * (attempt + 1))
    raise RuntimeError(f"Failed to download {url}: {last_err}")


def download_pool_images(pool_images: List[dict], max_workers: int = 24) -> Dict[int, str]:
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    checksums: Dict[int, str] = {}
    total = len(pool_images)
    done = 0
    t0 = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as ex:
        futures = [ex.submit(download_one_image, img) for img in pool_images]
        for fut in concurrent.futures.as_completed(futures):
            img_id, _, digest = fut.result()
            checksums[img_id] = digest
            done += 1
            if done % 250 == 0 or done == total:
                elapsed = time.time() - t0
                print(f"[Download] {done}/{total} images ready ({elapsed:.1f}s)")
    return checksums


def bbox_iou_and_proximity(box_a: List[float], box_b: List[float], img_w: float, img_h: float) -> float:
    """
    Deterministic geometric interaction score between a person bbox and a horse bbox:
    combines IoU + vertical/horizontal alignment + normalized area.
    box format in COCO: [x, y, width, height].
    """
    ax1, ay1, aw, ah = box_a
    bx1, by1, bw, bh = box_b
    ax2, ay2 = ax1 + aw, ay1 + ah
    bx2, by2 = bx1 + bw, by1 + bh

    inter_w = max(0.0, min(ax2, bx2) - max(ax1, bx1))
    inter_h = max(0.0, min(ay2, by2) - max(ay1, by1))
    inter_area = inter_w * inter_h
    union_area = max(1e-6, aw * ah + bw * bh - inter_area)
    iou = inter_area / union_area

    # Normalized center distance (closer centers -> higher interaction likelihood)
    acx, acy = (ax1 + ax2) / 2.0, (ay1 + ay2) / 2.0
    bcx, bcy = (bx1 + bx2) / 2.0, (by1 + by2) / 2.0
    diag = max(1.0, (img_w ** 2 + img_h ** 2) ** 0.5)
    center_dist_norm = (((acx - bcx) ** 2 + (acy - bcy) ** 2) ** 0.5) / diag
    proximity = 1.0 - min(1.0, center_dist_norm)

    area_frac = min(1.0, (aw * ah + bw * bh) / max(1.0, img_w * img_h))
    return 0.50 * iou + 0.35 * proximity + 0.15 * area_frac


def run_baseline_metadata_retrieval(pool_images: List[dict], instances_data: dict, k: int = TOP_K) -> List[dict]:
    """
    Baseline: Filter pool images using COCO object category annotations.
    COCO has 'person' (id=1) and 'horse' (id=19), but NO 'beach'/'ocean'/'sand' category.
    Images with both 'person' and 'horse' come first (tier 2), ranked by max geometric
    person-horse interaction score; if fewer than k exist, tier 1 ('horse' only) fills remaining slots.
    """
    cat_map = {c["id"]: c["name"] for c in instances_data["categories"]}
    pool_ids = {img["id"]: img for img in pool_images}

    anns_by_img: Dict[int, List[dict]] = {img_id: [] for img_id in pool_ids}
    for ann in instances_data["annotations"]:
        if ann.get("iscrowd", 0) == 1:
            continue
        img_id = ann["image_id"]
        if img_id in anns_by_img:
            anns_by_img[img_id].append(ann)

    scored = []
    for img_id, img_meta in pool_ids.items():
        anns = anns_by_img[img_id]
        persons = [a for a in anns if cat_map.get(a["category_id"]) == "person"]
        horses = [a for a in anns if cat_map.get(a["category_id"]) == "horse"]
        cats_present = sorted({cat_map.get(a["category_id"], "unknown") for a in anns})

        if persons and horses:
            tier = 2
            pair_scores = [
                bbox_iou_and_proximity(p["bbox"], h["bbox"], img_meta["width"], img_meta["height"])
                for p in persons
                for h in horses
            ]
            score = max(pair_scores)
        elif horses:
            tier = 1
            max_horse_area = max(h["bbox"][2] * h["bbox"][3] for h in horses)
            score = max_horse_area / max(1.0, img_meta["width"] * img_meta["height"])
        else:
            tier = 0
            score = 0.0

        scored.append({
            "image_id": img_id,
            "sample_id": f"coco-val2017-{img_id:012d}",
            "file_name": img_meta["file_name"],
            "tier": tier,
            "score": round(float(score), 6),
            "num_persons": len(persons),
            "num_horses": len(horses),
            "categories": cats_present,
        })

    # Deterministic sort: highest tier, highest geometric score, lowest image_id tie-breaker
    scored.sort(key=lambda x: (-x["tier"], -x["score"], x["image_id"]))
    for idx, item in enumerate(scored[:k], start=1):
        item["rank"] = idx
    return scored


def run_proposed_clip_retrieval(pool_images: List[dict], k: int = TOP_K, batch_size: int = 64) -> List[dict]:
    """
    Proposed: Multimodal semantic search with CLIP (openai/clip-vit-base-patch32).
    Caches normalized image embeddings to B/data/cache/clip_pool1500_embeddings.npz for instant demo re-runs.
    """
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file = CACHE_DIR / "clip_pool1500_embeddings.npz"

    device = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[CLIP] Loading {CLIP_MODEL_ID} on device={device}...")
    processor = CLIPProcessor.from_pretrained(CLIP_MODEL_ID, use_fast=False)
    model = CLIPModel.from_pretrained(CLIP_MODEL_ID).to(device)
    model.eval()

    expected_ids = np.array([img["id"] for img in pool_images], dtype=np.int64)
    img_embeds_np = None

    if cache_file.exists():
        cached = np.load(cache_file)
        if np.array_equal(cached["image_ids"], expected_ids):
            print(f"[CLIP] Loaded cached image embeddings from {cache_file.name}")
            img_embeds_np = cached["embeddings"]

    if img_embeds_np is None:
        all_embeds = []
        t0 = time.time()
        with torch.no_grad():
            for start in range(0, len(pool_images), batch_size):
                batch_meta = pool_images[start : start + batch_size]
                pil_imgs = [Image.open(IMG_DIR / m["file_name"]).convert("RGB") for m in batch_meta]
                inputs = processor(images=pil_imgs, return_tensors="pt").to(device)
                feats = model.get_image_features(**inputs)
                feats = feats / feats.norm(p=2, dim=-1, keepdim=True)
                all_embeds.append(feats.cpu().numpy())
                for im in pil_imgs:
                    im.close()
                done = min(start + batch_size, len(pool_images))
                if done % 320 == 0 or done == len(pool_images):
                    print(f"[CLIP] Encoded {done}/{len(pool_images)} images ({time.time() - t0:.1f}s)")
        img_embeds_np = np.vstack(all_embeds).astype(np.float32)
        np.savez_compressed(cache_file, image_ids=expected_ids, embeddings=img_embeds_np)
        print(f"[CLIP] Saved embeddings cache to {cache_file}")

    with torch.no_grad():
        text_inputs = processor(text=PROPOSED_PROMPTS, padding=True, truncation=True, return_tensors="pt").to(device)
        text_feats = model.get_text_features(**text_inputs)
        text_feats = text_feats / text_feats.norm(p=2, dim=-1, keepdim=True)
        # Ensemble average of normalized prompt embeddings, then re-normalize
        ensemble_text = text_feats.mean(dim=0, keepdim=True)
        ensemble_text = ensemble_text / ensemble_text.norm(p=2, dim=-1, keepdim=True)
        text_np = ensemble_text.cpu().numpy()[0]

    sims = img_embeds_np @ text_np  # Cosine similarity for each image in pool

    scored = []
    for img_meta, sim in zip(pool_images, sims):
        img_id = img_meta["id"]
        scored.append({
            "image_id": img_id,
            "sample_id": f"coco-val2017-{img_id:012d}",
            "file_name": img_meta["file_name"],
            "score": round(float(sim), 6),
        })

    scored.sort(key=lambda x: (-x["score"], x["image_id"]))
    for idx, item in enumerate(scored[:k], start=1):
        item["rank"] = idx
    return scored


def write_data_manifest(
    pool_images: List[dict],
    licenses_by_id: Dict[int, dict],
    checksums: Dict[int, str],
    scene_groups: Dict[int, str],
    out_csv: Path,
) -> None:
    fieldnames = [
        "sample_id",
        "source_name",
        "source_url",
        "source_version",
        "source_item_id",
        "access_date",
        "license_ref",
        "rights_status",
        "approved_use",
        "rights_checked_on",
        "rights_checked_by",
        "share_allowed",
        "transformations",
        "checksum",
        "role",
        "group_id",
    ]
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for img in pool_images:
            img_id = img["id"]
            lic_id = img["license"]
            lic_info = licenses_by_id[lic_id]
            lic_short = LICENSE_SHORT_NAMES.get(lic_id, lic_info["name"])
            lic_url = lic_info.get("url", "")
            license_ref = f"{lic_short} ({lic_url})" if lic_url else lic_short
            share_allowed = "yes" if lic_id in SHARE_ALLOWED_LICENSE_IDS else "no"

            writer.writerow({
                "sample_id": f"coco-val2017-{img_id:012d}",
                "source_name": "MS COCO 2017",
                "source_url": img["coco_url"],
                "source_version": "val2017",
                "source_item_id": str(img_id),
                "access_date": "2026-11-30",
                "license_ref": license_ref,
                "rights_status": "allowed",
                "approved_use": "lab",
                "rights_checked_on": "2026-11-30",
                "rights_checked_by": "Nguyen Chi Tai (A-017)",
                "share_allowed": share_allowed,
                "transformations": "none",
                "checksum": checksums.get(img_id, ""),
                "role": "pool",
                "group_id": scene_groups.get(img_id, "unknown"),
            })


def main():
    parser = argparse.ArgumentParser(description="Run Day 16 Track B retrieval pipeline on COCO val2017 subset.")
    parser.add_argument("--k", type=int, default=TOP_K, help="Top-K results per method (default: 10)")
    args = parser.parse_args()

    inst_path = ANNOT_DIR / "instances_val2017.json"
    cap_path = ANNOT_DIR / "captions_val2017.json"
    if not inst_path.exists():
        print(f"ERROR: Missing {inst_path}. Download COCO annotations first.", file=sys.stderr)
        sys.exit(1)

    print("[1/5] Loading COCO val2017 annotations...")
    instances_data = json.loads(inst_path.read_text(encoding="utf-8"))
    captions_by_img: Dict[int, List[str]] = {}
    if cap_path.exists():
        cap_data = json.loads(cap_path.read_text(encoding="utf-8"))
        for ann in cap_data["annotations"]:
            captions_by_img.setdefault(ann["image_id"], []).append(ann["caption"].strip())

    licenses_by_id = {lic["id"]: lic for lic in instances_data["licenses"]}

    print(f"[2/5] Locking candidate pool (N={POOL_SIZE}, seed={POOL_SEED})...")
    pool_images, excluded_images = select_locked_pool(instances_data, POOL_SIZE, POOL_SEED)
    print(f"      Eligible val2017 images: {len(instances_data['images']) - len(excluded_images)}, Excluded: {len(excluded_images)}, Locked Pool: {len(pool_images)}")

    print(f"[3/5] Downloading {len(pool_images)} pool images & computing SHA-256 checksums...")
    checksums = download_pool_images(pool_images)

    print(f"[4/5] Running Baseline (COCO object-category metadata filter, K={args.k})...")
    baseline_ranked = run_baseline_metadata_retrieval(pool_images, instances_data, k=args.k)

    print(f"[5/5] Running Proposed (CLIP {CLIP_MODEL_ID} multimodal retrieval, K={args.k})...")
    proposed_ranked = run_proposed_clip_retrieval(pool_images, k=args.k)

    # Enrich top-K summaries with captions & metadata for inspection
    pool_by_id = {img["id"]: img for img in pool_images}
    baseline_by_id = {item["image_id"]: item for item in baseline_ranked}

    def enrich_top_k(ranked_list: List[dict]) -> List[dict]:
        out = []
        for item in ranked_list[: args.k]:
            img_id = item["image_id"]
            meta = pool_by_id[img_id]
            lic_id = meta["license"]
            b_info = baseline_by_id[img_id]
            out.append({
                **item,
                "coco_url": meta["coco_url"],
                "flickr_url": meta.get("flickr_url", ""),
                "date_captured": meta.get("date_captured", ""),
                "license_id": lic_id,
                "license_name": LICENSE_SHORT_NAMES.get(lic_id, ""),
                "share_allowed": "yes" if lic_id in SHARE_ALLOWED_LICENSE_IDS else "no",
                "checksum": checksums[img_id],
                "coco_categories": b_info["categories"],
                "coco_captions": captions_by_img.get(img_id, []),
            })
        return out

    baseline_top_k = enrich_top_k(baseline_ranked)
    proposed_top_k = enrich_top_k(proposed_ranked)

    # Save detailed results JSON
    scene_groups_path = DATA_DIR / "scene_groups.json"
    scene_groups = {}
    if scene_groups_path.exists():
        scene_groups = {int(k): v for k, v in json.loads(scene_groups_path.read_text(encoding="utf-8")).items()}

    manifest_csv = ROOT_DIR / "data_manifest.csv"
    write_data_manifest(pool_images, licenses_by_id, checksums, scene_groups, manifest_csv)

    summary = {
        "pool_size": len(pool_images),
        "pool_seed": POOL_SEED,
        "k": args.k,
        "clip_model": CLIP_MODEL_ID,
        "prompts": PROPOSED_PROMPTS,
        "num_person_and_horse_in_pool": sum(1 for x in baseline_ranked if x["tier"] == 2),
        "num_horse_only_in_pool": sum(1 for x in baseline_ranked if x["tier"] == 1),
        "baseline_top_k": baseline_top_k,
        "proposed_top_k": proposed_top_k,
    }
    out_json = DATA_DIR / "retrieval_results.json"
    out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved retrieval summary -> {out_json}")
    print(f"Saved manifest ({len(pool_images)} rows) -> {manifest_csv}")


if __name__ == "__main__":
    main()
