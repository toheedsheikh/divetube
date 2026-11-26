import json

import pytest

pytest.importorskip("google.generativeai")

from src.analysis import gemini_batch_processor as gbp


def test_key_manager_rotates():
    km = gbp.KeyManager(["a", "b"])
    assert [km.get_next_key() for _ in range(3)] == ["a", "b", "a"]


def test_key_manager_needs_keys():
    with pytest.raises(ValueError):
        gbp.KeyManager([])


def test_prompt_contains_transcript():
    factory = gbp.PromptFactory(gbp.PROMPT_TEMPLATE_FILE)
    video = {
        "Video ID": "abc123",
        "Video Title": "How I built a thing",
        "Duration (s)": 600,
        "Transcript": "hello this is the transcript",
    }
    prompt = factory.create_prompt(video)
    assert "hello this is the transcript" in prompt
    assert "abc123" in prompt
    assert '"video_duration_minutes": 10' in prompt


def test_prompt_template_is_valid_json():
    with open(gbp.PROMPT_TEMPLATE_FILE, encoding="utf-8") as f:
        assert "prompt" in json.load(f)
