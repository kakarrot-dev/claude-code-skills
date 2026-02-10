---
name: video-prompt-generator
description: Generate cinema-grade video prompts from images for Kling/Seedance/Veo/Sora - intelligent scene analysis, bilingual output, platform-optimized
---

# Video Prompt Generator

## Overview

Generate professional, cinema-grade video prompts from images for AI video generation platforms. Analyzes images with cinematography expertise, applies platform-specific best practices, and produces bilingual structured prompts optimized for photorealistic output.

## When to Use

Use when:
- User requests video prompts for AI video generation
- Converting images to video (image-to-video)
- Targeting: Kling AI, Seedance, Google Veo, or OpenAI Sora
- Need cinema-grade realism and consistency
- First/last frame transitions (where supported)

## Core Features

- **Dynamic Platform Updates**: Auto-fetch latest capabilities and prompt guidelines for all platforms
- **Intelligent Scene Analysis**: Automatically identifies scene type (人物/风景/产品/动物) and applies specialized strategies
- **Cinema-Grade Framework**: 5-layer analysis (visual elements, cinematography, lighting, physics, narrative)
- **Bilingual Output**: Structured Chinese + English prompts
- **Smart Input Adaptation**: Handles 1-2 images based on platform first/last frame support
- **Iterative Refinement**: Supports prompt adjustment until satisfied

## Platform Capabilities Reference

Platform capabilities are fetched dynamically at runtime. Baseline knowledge:

| Platform | First/Last Frame | Max Duration | Resolution | Specialty |
|----------|------------------|--------------|------------|-----------|
| Kling AI | ✅ Yes | 15s | 4K | Multi-subject motion, audio sync |
| Seedance | ✅ Yes | - | - | Camera language, detailed character |
| Veo 3.1 | ✅ Yes | - | 720p/1080p | Professional terminology, sync audio |
| Sora 2 | ⚠️ Storyboard | 4/8/12s | Various | Multi-frame sequences |

---
