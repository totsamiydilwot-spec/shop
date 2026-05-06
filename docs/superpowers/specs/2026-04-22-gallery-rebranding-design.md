# Spec: Editorial Glass Gallery Rebranding

**Date**: 2026-04-22
**Topic**: Gallery Rebranding (Product List)
**Status**: Approved

## 1. Goal
Upgrade the "Meridian Gallery" (Product List) page to a premium editorial aesthetic inspired by the login page. The primary issues to solve are small font sizes and a basic background.

## 2. Design Principles
- **Editorial Luxury**: Large serif titles, ample whitespace, and fixed blurry backgrounds.
- **High Readability**: Increased font sizes for all interactive elements (sidebar, search, sorting).
- **Glassmorphism**: Use of `backdrop-filter: blur()` and semi-transparent overlays.

## 3. Visual Specifications

### 3.1. Background & Atmosphere
- **Base**: A fixed background image (abstract luxury) with a cream/white overlay.
- **Overlay**: `rgba(253, 252, 248, 0.85)` with `backdrop-filter: blur(20px)`.
- **Scrolling**: Content floats over the fixed glass background.

### 3.2. Typography (The "Big Fonts" Fix)
| Element | Current Size | Target Size | Style |
| :--- | :--- | :--- | :--- |
| **Page Title** ("Meridian Gallery.") | ~64px | **80px** | Serif (`var(--font-display)`), Bold, Letter-spacing -0.04em |
| **Sidebar Headers** ("Kategoriya", etc.) | 11px | **14px** | Uppercase, Bold (700), Letter-spacing 0.1em |
| **Filter Items** ("Rolex", etc.) | 14px | **17px** | Medium (500), Sans-serif |
| **Search Input Text** | 14px | **16px** | Standard Sans |
| **Price Input Text** | 13px | **15px** | Standard Sans |
| **Results Count Bar** | 14px | **16px** | Medium |
| **Sorting Dropdown** | 13px | **15px** | Medium |

### 3.3. Interaction & Animation
- **Hover Effects**: Suble scale/opacity changes for filter items.
- **Entrance**: `fade-up` animation for the header and sidebar blocks.

## 4. Components & Layout
- **Sidebar**: Sticky layout on the left.
- **Main Grid**: Floating cards on the right.
- **Mobile**: Responsive layout where filters collapse into a drawer or top-scroll area (preserving font sizes).

## 5. Success Criteria
- "Meridian Gallery." title is dominant and luxury-focused.
- No text in the sidebar feels "too small" or difficult to read.
- The background feel is consistent with the login page.
- All filtering and search functionality remains 100% operational.
