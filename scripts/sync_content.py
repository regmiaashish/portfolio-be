"""Bring an existing database's content in line with src/data/seed_content.json.

seed_content.py only fills EMPTY tables. This script is for a database that already has content
(production): it adds and updates, and never deletes.

- Profile: only `role` and `summary` change; name, contacts, socials and the résumé are kept.
- Career: entries are matched by company and period; role and summary are updated, missing ones
  added.
- Skills: groups are matched by title, updated or added.
- Projects: matched by slug (RENAMES maps an old slug to its new one, keeping the row). Text,
  stack, links and case study are updated; an existing project keeps its published flag, new ones
  are published. Screenshots listed in src/data/project_images/images.json are uploaded to S3
  once (a project whose image already has the same alt text is left alone); a replaced image is
  deleted from S3 by the content service, as in the admin.
- Order: the seed's items come first in the seed's order; anything else keeps its relative order
  after them.

Dry run by default; it prints what it would do. Run it with --apply to write:

    uv run python scripts/sync_content.py            (dry run)
    uv run python scripts/sync_content.py --apply

On the VM: sudo docker compose run --rm --entrypoint python api scripts/sync_content.py [--apply]
"""

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from seed_content import load_seed

from src.core.config import settings
from src.core.database import AsyncSessionLocal, engine
from src.repositories.content_repo import (
    CareerRepository,
    ProfileRepository,
    ProjectRepository,
    SkillGroupRepository,
)
from src.schemas.content_schema import ImageInput, ProjectInput
from src.services.content_service import ContentService
from src.services.storage_service import create_storage

IMAGES_DIR = Path(__file__).resolve().parents[1] / "src" / "data" / "project_images"

# Old slug -> new slug: the project is renamed in place (same row, same position history).
RENAMES = {"gains-garage": "adrenaline"}


def load_images(directory: Path = IMAGES_DIR) -> dict[str, dict[str, Any]]:
    """slug -> {file, alt, width, height}, from images.json next to the screenshots."""
    manifest = directory / "images.json"
    if not manifest.exists():
        return {}
    return json.loads(manifest.read_text(encoding="utf-8"))


def _ordered(seed_ids: list[Any], live_ids: list[Any]) -> list[Any]:
    """The seed's items in the seed's order, then every other live item in its current order."""
    rest = [item for item in live_ids if item not in seed_ids]
    return seed_ids + rest


async def sync_content(
    service: ContentService,
    seed: dict,
    *,
    apply: bool,
    images: dict[str, dict[str, Any]] | None = None,
    images_dir: Path = IMAGES_DIR,
) -> list[str]:
    """Compare the database with the seed; change it only when `apply`. Returns one line per
    action (or a single "nothing to change")."""
    images = images if images is not None else {}
    report: list[str] = []

    def say(line: str) -> None:
        report.append(line if apply else f"would {line}")

    # --- Profile -------------------------------------------------------------------------
    profile = await service.profiles.get()
    wanted = seed["profile"]
    if profile is None:
        say("create the profile")
        if apply:
            await service.update_profile(wanted)
    elif (profile.role, profile.summary) != (wanted.role, wanted.summary):
        say(f"update the profile role and summary (role: {wanted.role!r})")
        if apply:
            await service.profiles.save(role=wanted.role, summary=wanted.summary)

    # --- Career --------------------------------------------------------------------------
    live_career = await service.career.list_all()
    by_key = {(e.company, e.period): e for e in live_career}
    career_ids: list[Any] = []
    for item in seed["career"]:
        entry = by_key.get((item.company, item.period))
        if entry is None:
            say(f"add career entry {item.role} at {item.company} ({item.period})")
            if apply:
                career_ids.append((await service.create_career(item)).id)
            continue
        career_ids.append(entry.id)
        if (entry.role, entry.summary) != (item.role, item.summary):
            say(f"update career entry {item.company} ({item.period}) -> {item.role}")
            if apply:
                await service.update_career(entry.id, item)

    # --- Skills --------------------------------------------------------------------------
    live_skills = await service.skills.list_all()
    by_title = {g.title: g for g in live_skills}
    skill_ids: list[Any] = []
    for group in seed["skills"]:
        existing = by_title.get(group.title)
        if existing is None:
            say(f"add skill group {group.title} ({len(group.skills)} skills)")
            if apply:
                skill_ids.append((await service.create_skill_group(group)).id)
            continue
        skill_ids.append(existing.id)
        if (existing.description, list(existing.skills)) != (group.description, group.skills):
            say(f"update skill group {group.title} ({len(group.skills)} skills)")
            if apply:
                await service.update_skill_group(existing.id, group)

    # --- Projects ------------------------------------------------------------------------
    live_projects = await service.projects.list_all()
    by_slug = {p.slug: p for p in live_projects}
    for old, new in RENAMES.items():
        if old in by_slug and new not in by_slug:
            by_slug[new] = by_slug.pop(old)
    project_ids: list[Any] = []
    for item in seed["projects"]:
        current = by_slug.get(item.slug)
        image = await _image_for(service, item.slug, current, images, images_dir, apply, say)
        if current is None:
            say(f"add project {item.name} (/work/{item.slug})")
            if apply:
                data = item.model_copy(update={"image": image, "published": True})
                project_ids.append((await service.create_project(data)).id)
            continue
        project_ids.append(current.id)
        data = item.model_copy(update={"image": image, "published": current.published})
        if _project_differs(current, data):
            renamed = f" (slug {current.slug} -> {item.slug})" if current.slug != item.slug else ""
            say(f"update project {item.name}{renamed}")
            if apply:
                await service.update_project(current.id, data)

    # --- Order ---------------------------------------------------------------------------
    for label, repository, seed_ids, reorder in (
        ("career", service.career, career_ids, service.reorder_career),
        ("skill groups", service.skills, skill_ids, service.reorder_skills),
        ("projects", service.projects, project_ids, service.reorder_projects),
    ):
        live_ids = [item.id for item in await repository.list_all()]
        if not apply:
            # New items don't exist yet: compare only the order of the ones that do.
            known = [i for i in live_ids if i in seed_ids]
            missing = len(seed_ids) < (
                len(seed["career"])
                if label == "career"
                else len(seed["skills"])
                if label == "skill groups"
                else len(seed["projects"])
            )
            if known != seed_ids or missing:
                say(f"reorder the {label} to the seed's order")
            continue
        target = _ordered(seed_ids, live_ids)
        if target != live_ids:
            await reorder(target)
            say(f"reorder the {label} to the seed's order")

    extra = sorted(p.slug for p in live_projects if p.id not in project_ids)
    if extra:
        report.append(f"left as they are (not in the seed): {', '.join(extra)}")

    return report or ["nothing to change"]


async def _image_for(
    service: ContentService,
    slug: str,
    current: Any,
    images: dict[str, dict[str, Any]],
    images_dir: Path,
    apply: bool,
    say,
) -> ImageInput | None:
    """The image a project should end up with: the current one, or a newly uploaded screenshot."""
    kept = (
        ImageInput(
            key=current.image_key,
            alt=current.image_alt,
            width=current.image_width,
            height=current.image_height,
        )
        if current is not None and current.image_key
        else None
    )
    spec = images.get(slug)
    if spec is None or (kept is not None and kept.alt == spec["alt"]):
        return kept
    say(f"upload the screenshot {spec['file']} for /work/{slug}")
    if not apply:
        return kept
    data = (images_dir / spec["file"]).read_bytes()
    stored = await service.store_upload("project_image", data)
    return ImageInput(key=stored.key, alt=spec["alt"], width=spec["width"], height=spec["height"])


def _project_differs(current: Any, data: ProjectInput) -> bool:
    image = data.image
    return (
        current.slug,
        current.name,
        current.category,
        current.summary,
        list(current.stack),
        current.repo_url,
        current.demo_url,
        current.case_study,
        current.image_key,
        current.image_alt,
    ) != (
        data.slug,
        data.name,
        data.category,
        data.summary,
        list(data.stack),
        data.repo_url,
        data.demo_url,
        data.case_study.model_dump() if data.case_study else None,
        image.key if image else None,
        image.alt if image else None,
    )


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--apply", action="store_true", help="write the changes (default: dry run)")
    args = parser.parse_args()

    seed = load_seed()
    images = load_images()
    storage = create_storage(settings)
    if args.apply and images and storage is None:
        raise SystemExit(
            "S3 uploads are not configured (S3_BUCKET_NAME); can't upload screenshots."
        )
    async with AsyncSessionLocal() as session:
        service = ContentService(
            ProfileRepository(session),
            ProjectRepository(session),
            CareerRepository(session),
            SkillGroupRepository(session),
            storage=storage,
        )
        for line in await sync_content(service, seed, apply=args.apply, images=images):
            print(line)
    if not args.apply:
        print("\nDry run: nothing was written. Run again with --apply to make these changes.")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
