"""Transcript import: reviewed text only, idempotent, no unknown refs."""
import json

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

from apps.content.models import MediaAsset


def _write(tmp_path, entries):
    path = tmp_path / "transcripts.json"
    path.write_text(json.dumps({"transcripts": entries}, ensure_ascii=False), encoding="utf-8")
    return path


@pytest.mark.django_db
def test_import_transcripts_updates_audio(tmp_path):
    asset = MediaAsset.objects.create(kind="audio", source_ref="test:audio")
    path = _write(tmp_path, [{
        "source_ref": "test:audio",
        "transcript_de": "Guten Tag. Wie geht's?",
        "transcript_source": "book",
    }])
    call_command("import_transcripts", path=str(path))
    asset.refresh_from_db()
    assert asset.transcript_de == "Guten Tag. Wie geht's?"
    assert asset.transcript_source == "book"


@pytest.mark.django_db
def test_import_transcripts_rejects_unknown_ref(tmp_path):
    path = _write(tmp_path, [{
        "source_ref": "missing:audio",
        "transcript_de": "Hallo.",
        "transcript_source": "book",
    }])
    with pytest.raises(CommandError):
        call_command("import_transcripts", path=str(path))
    assert not MediaAsset.objects.filter(source_ref="missing:audio").exists()
