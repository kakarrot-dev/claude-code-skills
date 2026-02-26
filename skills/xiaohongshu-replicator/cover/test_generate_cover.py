"""Tests for generate_cover.py compare mode."""
import os
import tempfile
from pathlib import Path
from PIL import Image
import pytest

# 将 generate_cover 所在目录加入 path
import sys
sys.path.insert(0, str(Path(__file__).parent))
from generate_cover import (
    make_compare_background,
    generate_cover,
    WIDTH,
    HEIGHT,
)


@pytest.fixture
def sample_images(tmp_path):
    """Create sample test images."""
    paths = []
    for i, color in enumerate(["red", "blue", "green", "yellow", "purple", "orange"]):
        img = Image.new("RGB", (1080, 1440), color)
        p = tmp_path / f"img_{i}.png"
        img.save(str(p))
        paths.append(str(p))
    return paths


class TestMakeCompareBackground:
    def test_returns_correct_dimensions(self, sample_images):
        bg = make_compare_background(sample_images[0], sample_images[1], (0, 0, 0, 140))
        assert bg.size == (WIDTH, HEIGHT)

    def test_returns_rgba_image(self, sample_images):
        bg = make_compare_background(sample_images[0], sample_images[1], (0, 0, 0, 140))
        assert bg.mode == "RGBA"

    def test_with_budget_labels(self, sample_images):
        bg = make_compare_background(
            sample_images[0], sample_images[1], (0, 0, 0, 140),
            left_label="¥3,000", right_label="¥30,000",
        )
        assert bg.size == (WIDTH, HEIGHT)


class TestGenerateCoverCompareMode:
    def test_compare_style_creates_file(self, sample_images, tmp_path):
        output = str(tmp_path / "cover.png")
        generate_cover(
            image_paths=sample_images[:2],
            title="测试标题",
            subtitle="副标题",
            tags=["标签1"],
            style="compare",
            scheme_name="dark",
            output_path=output,
            budget_labels=["¥3,000", "¥30,000"],
        )
        assert os.path.exists(output)
        img = Image.open(output)
        assert img.size == (WIDTH, HEIGHT)

    def test_compare_style_with_no_labels(self, sample_images, tmp_path):
        output = str(tmp_path / "cover.png")
        generate_cover(
            image_paths=sample_images[:2],
            title="测试",
            subtitle="",
            tags=[],
            style="compare",
            scheme_name="cyber",
            output_path=output,
        )
        assert os.path.exists(output)


class TestMakeVoteBackground:
    def test_returns_correct_dimensions(self, sample_images):
        from generate_cover import make_vote_background
        bg = make_vote_background(sample_images[0], sample_images[1], (0, 0, 0, 140))
        assert bg.size == (WIDTH, HEIGHT)

    def test_returns_rgba_image(self, sample_images):
        from generate_cover import make_vote_background
        bg = make_vote_background(sample_images[0], sample_images[1], (0, 0, 0, 140))
        assert bg.mode == "RGBA"

    def test_with_labels(self, sample_images):
        from generate_cover import make_vote_background
        bg = make_vote_background(
            sample_images[0], sample_images[1], (0, 0, 0, 140),
            top_label="极简风", bottom_label="赛博风",
        )
        assert bg.size == (WIDTH, HEIGHT)


class TestGenerateCoverVoteMode:
    def test_vote_style_creates_file(self, sample_images, tmp_path):
        output = str(tmp_path / "cover_vote.png")
        generate_cover(
            image_paths=sample_images[:2],
            title="测试标题",
            subtitle="副标题",
            tags=["标签1"],
            style="vote",
            scheme_name="dark",
            output_path=output,
            budget_labels=["极简风", "赛博风"],
        )
        assert os.path.exists(output)
        img = Image.open(output)
        assert img.size == (WIDTH, HEIGHT)

    def test_vote_style_no_labels(self, sample_images, tmp_path):
        output = str(tmp_path / "cover_vote.png")
        generate_cover(
            image_paths=sample_images[:2],
            title="测试",
            subtitle="",
            tags=[],
            style="vote",
            scheme_name="warm",
            output_path=output,
        )
        assert os.path.exists(output)
