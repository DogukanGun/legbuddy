---
name: Cyber-Structuralist
colors:
  surface: '#101417'
  surface-dim: '#101417'
  surface-bright: '#36393e'
  surface-container-lowest: '#0b0f12'
  surface-container-low: '#181c20'
  surface-container: '#1c2024'
  surface-container-high: '#272a2e'
  surface-container-highest: '#323539'
  on-surface: '#e0e2e8'
  on-surface-variant: '#c7c6ca'
  inverse-surface: '#e0e2e8'
  inverse-on-surface: '#2d3135'
  outline: '#919094'
  outline-variant: '#46464a'
  surface-tint: '#c8c6c7'
  primary: '#c8c6c7'
  on-primary: '#313031'
  primary-container: '#0a0a0b'
  on-primary-container: '#7a797a'
  inverse-primary: '#5f5e5f'
  secondary: '#b3c5ff'
  on-secondary: '#002b75'
  secondary-container: '#005dea'
  on-secondary-container: '#e2e7ff'
  tertiary: '#00e383'
  on-tertiary: '#00391d'
  tertiary-container: '#000d04'
  on-tertiary-container: '#008c4e'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#e5e2e3'
  primary-fixed-dim: '#c8c6c7'
  on-primary-fixed: '#1c1b1c'
  on-primary-fixed-variant: '#474647'
  secondary-fixed: '#dae1ff'
  secondary-fixed-dim: '#b3c5ff'
  on-secondary-fixed: '#001849'
  on-secondary-fixed-variant: '#003fa4'
  tertiary-fixed: '#5bffa1'
  tertiary-fixed-dim: '#00e383'
  on-tertiary-fixed: '#00210e'
  on-tertiary-fixed-variant: '#00522c'
  background: '#101417'
  on-background: '#e0e2e8'
  surface-variant: '#323539'
typography:
  h1:
    fontFamily: Inter
    fontSize: 40px
    fontWeight: '700'
    lineHeight: '1.2'
    letterSpacing: -0.02em
  h2:
    fontFamily: Inter
    fontSize: 32px
    fontWeight: '700'
    lineHeight: '1.2'
  h3:
    fontFamily: Inter
    fontSize: 24px
    fontWeight: '600'
    lineHeight: '1.3'
  body-lg:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '400'
    lineHeight: '1.6'
  body-md:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: '1.6'
  code-cite:
    fontFamily: Space Grotesk
    fontSize: 14px
    fontWeight: '500'
    lineHeight: '1.4'
    letterSpacing: 0.05em
  label-caps:
    fontFamily: Space Grotesk
    fontSize: 12px
    fontWeight: '700'
    lineHeight: '1'
spacing:
  base: 4px
  xs: 8px
  sm: 16px
  md: 24px
  lg: 48px
  xl: 80px
  safe-area-bottom: 120px
---

## Brand & Style

This design system establishes a "Cyber-Structuralist" aesthetic, merging the precision of legal knowledge graphs with a high-performance technical interface. It targets legal professionals who require rapid data synthesis and high-stakes risk assessment. 

The brand personality is authoritative, analytical, and uncompromisingly modern. By blending the translucency of **Glassmorphism** with the raw, structural impact of **Neubrutalism**, the UI evokes a sense of "digital physicalism"—where data has weight, depth, and tangible consequence. The experience should feel like navigating a high-density intelligence terminal, shifting between ethereal information layers and heavy, actionable nodes.

## Colors

The palette is optimized for long-duration focus in low-light environments. The foundation is a **Deep Charcoal/Black** that provides infinite depth for the knowledge graph. 

- **Electric Blue**: Used for system-critical paths, primary interactive nodes, and active states.
- **Neon Green (Low Risk)**, **Amber (Medium Risk)**, and **Vivid Red (High Risk)**: These functional colors must be high-chroma to pierce through the dark background, providing instant semantic meaning to legal clauses and data nodes.
- **Surface Colors**: Utilize semi-transparent variants of the neutral palette to create glass layers without losing the "void" feel of the deep black background.

## Typography

Typography leverages a dual-font strategy to distinguish between human-readable intent and machine-processed data. 

**Inter** provides maximum legibility for legal prose and interface labels. **Space Grotesk** is reserved for "Fact-Cite" links, legal citations, and metadata, evoking a "structured data" feel that mimics code or high-end technical documentation. All headings are rendered in **Crisp White** (#FFFFFF), while body text utilizes **Silver** (#C5C5C5) to reduce eye strain and establish visual hierarchy.

## Layout & Spacing

This design system employs a **Bottom-Heavy Ergonomic** model. All primary navigation, search inputs, and high-frequency toggles are anchored within the bottom 60% of the viewport to facilitate one-handed interaction on mobile and reduce cognitive load on desktop.

The grid is a fluid system with tight gutters (16px) to maintain a sense of information density. Large margins (80px+) are used at the top of the screen for ambient status displays and breadcrumbs, while the core "action zone" at the bottom utilizes condensed padding to keep interactive nodes within reach.

## Elevation & Depth

Depth is articulated through a contrast between **background blurs** and **hard offsets**.

1.  **Level 0 (The Void):** Deep Charcoal background.
2.  **Level 1 (Glass Layers):** Overlays and cards use a 20px Backdrop Blur with a 1px solid border (White @ 10% opacity). This creates a sense of "floating" data.
3.  **Level 2 (Interactive Nodes):** Actionable items use Neubrutalist principles. These elements have 0 blur on their shadows; instead, they use a hard 4px or 8px offset in a darker shade or the accent color to appear physically extruded from the glass.
4.  **Z-Axis Polish:** Use subtle glow effects (box-shadow with high blur) around High-Risk nodes to simulate light emission.

## Shapes

The shape language is strictly **Sharp (0px)** for primary interactive components and nodes to reinforce the "Brutalist" influence and the precision of the law. 

However, to accommodate the **Glassmorphism** overlays, a "Soft" (4px) radius may be applied *only* to the background blur containers to prevent the UI from feeling overly aggressive. Interactive buttons, checkboxes, and "Node" blocks must remain perfectly rectangular with thick 2px strokes.

## Components

### Interactive Nodes
The core component. Features a **2px solid stroke** in a status color (Blue, Green, Red) with a **4px hard drop shadow** (offset-x: 4, offset-y: 4, blur: 0). On hover or tap, the shadow "compresses" (0px offset) to simulate a physical button press.

### Plain English Toggle
A tactile, wide slider. Unlike standard OS toggles, this uses a rectangular thumb. Labels ("OFF" / "ON" or "EXCLUDE" / "INCLUDE") are set in **Space Grotesk** and sit inside the track. The transition should feel "heavy" with a slight bounce.

### Glass Cards
Used for document previews and secondary info. Background: `rgba(20, 20, 22, 0.7)`. Backdrop Filter: `blur(15px)`. Border: `1px solid rgba(255, 255, 255, 0.1)`.

### Primary Action Buttons
High-contrast Neubrutalist blocks. Electric Blue background with Black text. No rounded corners. Hard black shadow.

### Fact-Cite Links
Small, pill-like tags (though sharp-edged) using the Mono font. They appear as "chips" that bridge the gap between two glass layers, indicating a data relationship.

### Ergonomic Input
The main search/query bar is anchored 40px from the bottom of the screen, utilizing a thick border and high-contrast focus state.