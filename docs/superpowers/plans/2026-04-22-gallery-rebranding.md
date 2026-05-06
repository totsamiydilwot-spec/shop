# Meridian Gallery Rebranding Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rebrand the product list page with a premium glassmorphism aesthetic and significantly larger fonts for better readability.

**Architecture:** 
- Apply a fixed background with blur and color overlay to the main store page container.
- Update inline styles and CSS blocks in `product_list.html` to upscale typography across headers, sidebar filters, and action bars.
- Ensure all elements remain functional within the existing AJAX/Partial system.

**Tech Stack:** HTML, CSS (Glassmorphism), Django Templates.

---

### Chunk 1: Aesthetics & Typography Fix

### Task 1: Background & Header Transformation
**Files:**
- Modify: `c:\Users\tot.samiy\Downloads\skill\skill\templates\catalog\product_list.html`

- [ ] **Step 1: Implement Glassmorphism Background**
Add the fixed blurry background logic to the `.meridian-store-page` class.
```html
<style>
    .meridian-store-page {
        position: relative;
        min-height: 100vh;
        background: url('https://images.unsplash.com/photo-1523170335258-f5ed11844a49?auto=format&fit=crop&w=1200&q=80') center/cover no-repeat fixed;
        padding-bottom: 100px;
    }
    .meridian-store-page::before {
        content: "";
        position: absolute;
        inset: 0;
        background: rgba(253, 252, 248, 0.88);
        backdrop-filter: blur(25px);
        -webkit-backdrop-filter: blur(25px);
        z-index: 0;
    }
    /* Ensure content stays above the background blur */
    #store-ajax-root, .store-header { position: relative; z-index: 1; }
</style>
```

- [ ] **Step 2: Upscale Main Header**
Update the "Meridian Gallery." title to be more dominant (80px).
```html
<h1 style="font-size: 80px; font-weight: 700; letter-spacing: -0.04em; margin: 0; line-height: 0.9; color: var(--brand-black); font-family: var(--font-display);">Meridian Gallery.</h1>
```

### Task 2: The "Big Fonts" Sidebar Fix
**Files:**
- Modify: `c:\Users\tot.samiy\Downloads\skill\skill\templates\catalog\product_list.html`

- [ ] **Step 1: Increase Sidebar Labels**
Update "Kategoriya", "Brend", "Narx", "Mavjudligi" labels from 11px to 14px.
- Modify line 58: `font-size:14px; letter-spacing:0.1em;`
- Modify line 78: `font-size:14px; letter-spacing:0.1em;`
- Modify line 94: `font-size:14px; letter-spacing:0.1em;`
- Modify line 128: `font-size:14px; letter-spacing:0.1em;`

- [ ] **Step 2: Increase Filter Navigation Items**
Update item links (Barchasi, Categories, Brands) from 14px to 17px.
- Modify lines 61, 66 (Category links): `font-size:17px;`
- Modify lines 81, 84 (Brand chips): `font-size:14px;` (from 12px)
- Modify lines 131, 140 (Stock toggle): `font-size:16px;`

- [ ] **Step 3: Refine Search & Price Inputs**
- Modify line 31 (Search input): `font-size:16px; padding:14px 44px;`
- Modify lines 107, 115 (Price inputs): `font-size:15px; padding:12px;`
- Modify line 118 (Apply button): `font-size:15px; padding:12px;`

### Task 3: Main Content Area Refinement
**Files:**
- Modify: `c:\Users\tot.samiy\Downloads\skill\skill\templates\catalog\product_list.html`

- [ ] **Step 1: Upscale Results Count & Sort Dropdown**
- Modify line 154: `font-size:16px;`
- Modify line 164: `font-size:15px; padding:8px 20px;`

- [ ] **Step 2: Verify SPA Compatibility**
Ensure `data-ajax-zone` and `id="store-ajax-root"` are preserved so the glass background persists during filtering.
