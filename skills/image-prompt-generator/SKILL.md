---
name: image-prompt-generator
description: Use when generating image prompts for AI models like Gemini Image, especially when dealing with reference images requiring subject consistency, photorealistic quality, or avoiding AI-generated aesthetics
---

# Image Prompt Generator

## Overview

Generate photography-grade, anti-AI image prompts for models like Gemini Image. Ensures subject consistency across reference images and emphasizes photorealism through technical photography parameters.

## When to Use

Use when:
- User requests image prompts for AI image generation
- Reference images provided (1-5 images)
- Need to maintain specific subject features (face, objects)
- Goal is photorealistic, not AI-generated aesthetic
- Target model: Gemini Image, DALL-E, Midjourney, etc.

## Critical Anti-Patterns from Testing

Testing revealed Claude consistently makes these mistakes WITHOUT this skill:

| Failure Pattern | What Happens | Impact |
|-----------------|--------------|--------|
| Missing subject preservation | Describes features but no explicit "preserve exactly" instruction | Subject changes in generation |
| No anti-AI strategies | Omits grain, imperfection, real camera specs | Output looks AI-generated |
| Missing negative prompts | No explicit "avoid" section | Model adds unwanted AI artifacts |
| Vague equipment | "professional camera" instead of "Leica M10" | Generic digital look |
| Missing technical details | No f-stop, color temperature, lighting ratio | Flat, unrealistic lighting |
| No structured analysis | Direct output, no confirmation workflow | User can't verify approach |

## Workflow

```
1. Analyze Reference Images (if provided)
   └─> Tag each as: [CORE SUBJECT] or [REFERENCE ELEMENT]
   └─> Show analysis → Ask user to confirm

2. Determine User Goal
   └─> Check user's initial request:
       ├─ Contains "similar"/"类似"/"same style" → Generate similar to reference
       ├─ Contains specific changes → Use those changes
       └─ No goal specified → Ask "What image do you want to generate?"

   CRITICAL: Don't ask for goal if user already specified it!

3. Generate Structured Bilingual Prompt
   └─> Follow EXACT section structure below

4. Present to User
   └─> Ask: Continue or adjust?
```

## Mandatory Prompt Structure

**CRITICAL: Every prompt MUST have these sections in this order:**

### English Version (for AI model)

```
**[Subject Preservation]** (if core subject exists)
Preserve exactly the [facial features/object characteristics] from Image 1,
with absolutely no modifications. Keep [specific details] identical.

**[Core Description]**
[Detailed subject description with applied changes]

**[Scene & Composition]**
[Environment, composition method, framing, perspective]

**[Lighting & Atmosphere]**
[Light type, direction, quality, lighting ratio (2:1, 3:1), color temp (4500K), mood]

**[Photography Technical Parameters]**
- Lens: [specific focal length] (e.g., 85mm f/1.4, Carl Zeiss Planar 85mm)
- Aperture: [f-stop with depth effect]
- Camera: [real brand/model] (e.g., Leica M10, Canon 5D Mark IV, Sony A7R IV)
- Film aesthetic: [film stock] (e.g., Kodak Portra 400, Fujifilm Pro 400H)
- Grain: Subtle natural film grain
- Sensor: Full-frame 24MP
- Real photography, not CGI, natural imperfections

**[Style Direction]**
[Photography genre, reference photographers if relevant, aesthetic positioning]

**[Negative Prompts]**
Avoid: AI-generated look, over-saturation, over-sharpening, plastic skin texture,
flawless perfection, digital artifacts, HDR effect
```

### Chinese Version (for user understanding)

同样的结构，用中文表达。

## Anti-AI Techniques (Must Include)

**Every prompt must include at least 3 of these:**

1. **Real Equipment**
   - Cameras: Leica M10/M11, Canon 5D Mark IV, Sony A7R IV, Nikon D850, Fujifilm XT5
   - Lenses: Carl Zeiss 85mm f/1.4, Canon EF 50mm f/1.2L, Sigma Art 35mm f/1.4
   - Film: Kodak Portra 400/800, Fujifilm Pro 400H, Cinestill 800T

2. **Natural Imperfections**
   - "natural skin texture with visible pores"
   - "subtle film grain"
   - "moderate noise, ISO 800"
   - "soft gradation, not oversaturated"
   - "natural color balance, slight color cast"

3. **Reality Assertions**
   - "real photography, not CGI"
   - "shot by professional photographer"
   - "natural scene, candid moment"
   - "authentic lighting, uneven natural light"

4. **Technical Specificity**
   - Lighting ratio: 2:1 (soft), 3:1 (moderate), 4:1+ (dramatic)
   - Color temperature: 3200K (warm), 4500K (neutral), 5500K (daylight), 6500K (cool)
   - Specific f-stops: f/1.2-1.4 (ultra shallow), f/1.8-2.0 (shallow), f/5.6-8 (deep)

## Reference Image Analysis Format

When analyzing images, use this exact format:

```
📸 Image 1 Analysis
- Subject: [what is it]
- Classification: 【CORE SUBJECT】Must maintain consistency
- Technical: [depth of field, focal length effect, composition]
- Lighting: [type, direction, quality]
- Style: [aesthetic, mood]

📸 Image 2 Analysis
- Subject: [what is it]
- Classification: 【REFERENCE ELEMENT】Can be modified/combined
- Key features: [relevant attributes]
- Style: [aesthetic notes]

Please confirm:
✓ Analysis accurate, continue
✗ Need adjustment (please specify)
```

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| "Preserve features" (weak) | "Preserve exactly the facial features... with absolutely no modifications" |
| No negative prompts | Always include **[Negative Prompts]** section |
| "professional camera" | "Leica M10 with Carl Zeiss 85mm f/1.4" |
| "good lighting" | "Soft window light from left, 2:1 lighting ratio, 4500K color temperature" |
| Skip user confirmation | Always show analysis → wait for confirmation |
| Missing section | Check all 7 sections present (Subject Preservation, Core, Scene, Lighting, Technical, Style, Negative) |
| Asking for goal when already specified | If user said "similar"/"类似", don't ask again - proceed to generate |

## Quick Reference: Prompt Checklist

Before presenting prompt to user, verify:
- [ ] All 7 mandatory sections present (or 6 if no core subject)
- [ ] Subject preservation uses "preserve exactly" + "absolutely no modifications"
- [ ] At least 3 anti-AI techniques included
- [ ] Specific camera/lens/film mentioned (not generic)
- [ ] Lighting includes ratio + color temp numbers
- [ ] Negative prompts section exists
- [ ] Bilingual output (English + Chinese)
- [ ] User confirmed reference image analysis (if images provided)

## Real-World Impact

**Without this skill:** Prompts produce AI-looking images with plastic skin, oversaturated colors, subject inconsistency.

**With this skill:** Photographic-quality outputs with natural imperfections, correct subject preservation, film-like aesthetics.
