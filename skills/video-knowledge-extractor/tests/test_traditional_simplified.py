#!/usr/bin/env python3
"""Tests for traditional-to-simplified Chinese conversion."""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from utils import traditional_to_simplified


def test_traditional_to_simplified_basic():
    """Test basic traditional to simplified conversion."""
    traditional = "提示詞"
    expected = "提示词"
    result = traditional_to_simplified(traditional)
    assert result == expected, f"Expected '{expected}', got '{result}'"


def test_traditional_to_simplified_mixed():
    """Test conversion with mixed traditional and simplified text."""
    traditional = "你的AI圖之所以講是因為你不是在寫提示詞而是在許願"
    # Should convert: 圖→图, 寫→写, 詞→词, 許願→许愿
    result = traditional_to_simplified(traditional)
    # Verify key conversions happened
    assert "图" in result, "Failed to convert 圖 to 图"
    assert "提示词" in result, "Failed to convert 提示詞 to 提示词"
    assert "写" in result, "Failed to convert 寫 to 写"
    assert "许愿" in result, "Failed to convert 許願 to 许愿"


def test_traditional_to_simplified_already_simplified():
    """Test that already-simplified text is unchanged."""
    simplified = "提示词工程"
    result = traditional_to_simplified(simplified)
    assert result == simplified, "Should not change already-simplified text"


def test_traditional_to_simplified_empty():
    """Test empty string handling."""
    result = traditional_to_simplified("")
    assert result == "", "Empty string should return empty string"


def test_traditional_to_simplified_none():
    """Test None handling."""
    result = traditional_to_simplified(None)
    assert result is None or result == "", "None should return None or empty string"


if __name__ == '__main__':
    print("Running traditional-to-simplified conversion tests...")

    try:
        test_traditional_to_simplified_basic()
        print("✓ test_traditional_to_simplified_basic")
    except AssertionError as e:
        print(f"✗ test_traditional_to_simplified_basic: {e}")

    try:
        test_traditional_to_simplified_mixed()
        print("✓ test_traditional_to_simplified_mixed")
    except AssertionError as e:
        print(f"✗ test_traditional_to_simplified_mixed: {e}")

    try:
        test_traditional_to_simplified_already_simplified()
        print("✓ test_traditional_to_simplified_already_simplified")
    except AssertionError as e:
        print(f"✗ test_traditional_to_simplified_already_simplified: {e}")

    try:
        test_traditional_to_simplified_empty()
        print("✓ test_traditional_to_simplified_empty")
    except AssertionError as e:
        print(f"✗ test_traditional_to_simplified_empty: {e}")

    try:
        test_traditional_to_simplified_none()
        print("✓ test_traditional_to_simplified_none")
    except AssertionError as e:
        print(f"✗ test_traditional_to_simplified_none: {e}")

    print("\nAll tests completed!")
