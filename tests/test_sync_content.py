"""scripts/sync_content.py: bringing a database that already has content up to the seed."""

import asyncio
import sys
from pathlib import Path

from src.schemas.content_schema import (
    CareerInput,
    ImageInput,
    ProjectInput,
    SkillGroupInput,
)
from src.services.content_service import ContentService
from tests.content_fakes import ContentFakes, FakeStorage

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from seed_content import load_seed
from sync_content import load_images, sync_content

OLD_LOGO_KEY = ContentService.new_upload_key("project_image", "image/png")


def _project(slug: str, name: str, **extra) -> ProjectInput:
    return ProjectInput(
        slug=slug, name=name, category="Old", summary="Old text.", published=True, **extra
    )


def _live_site() -> ContentFakes:
    """What production looked like before: the first five projects plus one added in the admin."""
    fakes = ContentFakes(FakeStorage())
    service = fakes.service()
    seed = load_seed()
    old_profile = seed["profile"].model_copy(
        update={"role": "Backend & AI engineer", "summary": "Old.", "resume_url": None}
    )

    async def fill():
        await service.update_profile(old_profile)
        logo = ImageInput(key=OLD_LOGO_KEY, alt="Fagoon Upgrade logo", width=575, height=373)
        for item in (
            _project("fagoon-upgrade", "Fagoon Upgrade", image=logo),
            _project("gains-garage", "Gains Garage backend"),
            _project("alliance", "Alliance backend"),
            _project("jarvis", "Jarvis voice assistant"),
            _project("cricket-management-system", "Cricket management system"),
            _project("my-side-project", "Something added in the admin"),
        ):
            await service.create_project(item)
        for entry in seed["career"]:
            await service.create_career(entry.model_copy(update={"role": "Old role"}))
        for title in ("Backend", "AI integration", "Infrastructure"):
            await service.create_skill_group(
                SkillGroupInput(title=title, description="Old.", skills=["Python"])
            )

    asyncio.run(fill())
    return fakes


def _run(fakes: ContentFakes, *, apply: bool) -> list[str]:
    return asyncio.run(
        sync_content(fakes.service(), load_seed(), apply=apply, images=load_images())
    )


def _slugs(fakes: ContentFakes) -> list[str]:
    return [p.slug for p in asyncio.run(fakes.projects.list_all())]


def test_dry_run_reports_and_writes_nothing():
    fakes = _live_site()
    before = _slugs(fakes)

    report = _run(fakes, apply=False)

    assert _slugs(fakes) == before
    assert fakes.storage.put == []
    assert fakes.profiles.profile.role == "Backend & AI engineer"
    assert any("slug gains-garage -> adrenaline" in line for line in report)
    assert any(line.startswith("would add project Connect") for line in report)
    assert any("would upload the screenshot fagoon-upgrade.webp" in line for line in report)
    assert "left as they are (not in the seed): my-side-project" in report


def test_apply_updates_in_place_and_never_deletes():
    fakes = _live_site()
    gains_garage = asyncio.run(fakes.projects.get_by_slug("gains-garage"))
    alliance = asyncio.run(fakes.projects.get_by_slug("alliance"))
    alliance.published = False  # hidden in the admin: stays hidden
    seed = load_seed()
    images = load_images()

    _run(fakes, apply=True)

    seed_slugs = [p.slug for p in seed["projects"]]
    assert _slugs(fakes) == [*seed_slugs, "my-side-project"]
    # Renamed in place: same row, new slug and text.
    adrenaline = asyncio.run(fakes.projects.get_by_slug("adrenaline"))
    assert adrenaline.id == gains_garage.id
    assert adrenaline.name == "Adrenaline"
    assert asyncio.run(fakes.projects.get_by_slug("gains-garage")) is None
    assert asyncio.run(fakes.projects.get_by_slug("alliance")).published is False
    assert asyncio.run(fakes.projects.get_by_slug("cod2connect")).published is True
    # One upload per screenshot; the replaced logo is deleted from S3, as in the admin.
    assert len(fakes.storage.put) == len(images)
    assert fakes.storage.deleted == [OLD_LOGO_KEY]
    upgrade = asyncio.run(fakes.projects.get_by_slug("fagoon-upgrade"))
    assert upgrade.image_alt == images["fagoon-upgrade"]["alt"]
    assert upgrade.image_key != OLD_LOGO_KEY
    # Profile: role and summary only.
    profile = fakes.profiles.profile
    assert (profile.role, profile.summary) == (seed["profile"].role, seed["profile"].summary)
    assert profile.email == seed["profile"].email
    # Career and skills follow the seed, in its order.
    career = asyncio.run(fakes.career.list_all())
    assert [c.role for c in career] == [c.role for c in seed["career"]]
    skills = asyncio.run(fakes.skills.list_all())
    assert [g.title for g in skills] == [g.title for g in seed["skills"]]


def test_a_second_run_changes_nothing():
    fakes = _live_site()
    _run(fakes, apply=True)
    uploads = len(fakes.storage.put)

    assert _run(fakes, apply=True) == ["left as they are (not in the seed): my-side-project"]
    assert _run(fakes, apply=False) == ["left as they are (not in the seed): my-side-project"]
    assert len(fakes.storage.put) == uploads


def test_an_empty_database_gets_everything():
    fakes = ContentFakes(FakeStorage())

    report = _run(fakes, apply=True)

    assert report[0] == "create the profile"
    assert _slugs(fakes) == [p.slug for p in load_seed()["projects"]]
    assert all(p.published for p in asyncio.run(fakes.projects.list_all()))


def test_career_entries_not_in_the_seed_are_kept_after_the_seed():
    fakes = _live_site()
    extra = CareerInput(role="Volunteer", company="Somewhere", period="2023", summary="Kept.")
    asyncio.run(fakes.service().create_career(extra))

    _run(fakes, apply=True)

    career = asyncio.run(fakes.career.list_all())
    assert career[-1].company == "Somewhere"
    assert len(career) == len(load_seed()["career"]) + 1
