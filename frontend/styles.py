"""Design system and custom CSS styling for the DocuMind Streamlit interface."""

from __future__ import annotations

import streamlit as st


CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --dm-bg: #F8FAFC;
    --dm-surface: #FFFFFF;
    --dm-surface-subtle: #F1F5F9;
    --dm-border: #E2E8F0;
    --dm-border-strong: #CBD5E1;
    --dm-text: #0F172A;
    --dm-text-secondary: #475569;
    --dm-text-muted: #64748B;
    --dm-navy: #0F172A;
    --dm-navy-hover: #1E293B;
    --dm-accent: #1D4ED8;
    --dm-accent-hover: #1E40AF;
    --dm-accent-soft: #EFF6FF;
    --dm-accent-border: #BFDBFE;
    --dm-amber-text: #92400E;
    --dm-amber-bg: #FFFBEB;
    --dm-amber-border: #FDE68A;
    --dm-amber-dot: #D97706;
    --dm-radius-sm: 8px;
    --dm-radius-md: 12px;
    --dm-shadow-xs: 0 1px 2px rgba(15, 23, 42, 0.04);
    --dm-shadow-sm: 0 1px 3px rgba(15, 23, 42, 0.05), 0 1px 2px rgba(15, 23, 42, 0.03);
    --dm-font: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}

/* Base light SaaS canvas (protects contrast even if browser prefers dark mode) */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background-color: var(--dm-bg) !important;
    color: var(--dm-text) !important;
    font-family: var(--dm-font);
}

/* Apply font to prose elements while preserving Streamlit Material icon fonts */
.stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp p, .stApp li, .stApp label, .stApp input, .stApp textarea, .stApp button {
    font-family: var(--dm-font);
}

[data-testid="stIconMaterial"],
.material-symbols-rounded,
.material-icons {
    font-family: "Material Symbols Rounded" !important;
}

/* Remove default Streamlit header clutter while keeping sidebar toggle accessible */
[data-testid="stHeader"] {
    background-color: rgba(248, 250, 252, 0.88) !important;
    backdrop-filter: blur(8px);
    height: 2.75rem;
}

[data-testid="stToolbarActions"],
[data-testid="stAppDeployButton"],
[data-testid="stStatusWidget"],
#MainMenu,
footer {
    display: none !important;
}

[data-testid="stSidebarCollapseButton"] button,
[data-testid="stExpandSidebarButton"] {
    color: var(--dm-text-secondary) !important;
}

/* Main container spacing */
.block-container {
    padding-top: 1.5rem !important;
    padding-bottom: 2.5rem !important;
    padding-left: 2.25rem !important;
    padding-right: 2.25rem !important;
    max-width: 1320px !important;
}

@media (max-width: 768px) {
    .block-container {
        padding-left: 1rem !important;
        padding-right: 1rem !important;
        padding-top: 1rem !important;
    }
}

/* Sidebar shell */
[data-testid="stSidebar"] {
    background-color: var(--dm-surface) !important;
    border-right: 1px solid var(--dm-border) !important;
}

[data-testid="stSidebarContent"] {
    padding: 0.25rem 0.9rem 1rem 0.9rem !important;
    display: flex;
    flex-direction: column;
    min-height: 100%;
}

[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.35rem;
}

[data-testid="stSidebar"] hr {
    margin: 0.75rem 0 !important;
    border-color: var(--dm-border) !important;
}

/* Sidebar brand block */
.dm-brand {
    display: flex;
    align-items: center;
    gap: 0.65rem;
    padding: 0.25rem 0.2rem 0.85rem 0.2rem;
}

.dm-brand-mark {
    width: 34px;
    height: 34px;
    border-radius: 9px;
    background: var(--dm-navy);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.16);
}

.dm-brand-text {
    display: flex;
    flex-direction: column;
    line-height: 1.15;
}

.dm-brand-name {
    font-size: 0.98rem;
    font-weight: 700;
    color: var(--dm-text);
    letter-spacing: -0.02em;
}

.dm-brand-tagline {
    font-size: 0.7rem;
    font-weight: 500;
    color: var(--dm-text-muted);
    letter-spacing: 0.01em;
}

.dm-sidebar-label {
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--dm-text-muted);
    padding: 0.55rem 0.45rem 0.2rem 0.45rem;
}

/* Sidebar primary CTA (New Conversation) */
[class*="st-key-dm_nav_cta"] button {
    background-color: var(--dm-navy) !important;
    color: #FFFFFF !important;
    border: 1px solid var(--dm-navy) !important;
    border-radius: var(--dm-radius-sm) !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    padding: 0.5rem 0.85rem !important;
    justify-content: center !important;
    box-shadow: var(--dm-shadow-xs) !important;
    transition: background-color 0.15s ease, border-color 0.15s ease;
}

[class*="st-key-dm_nav_cta"] button:hover {
    background-color: var(--dm-navy-hover) !important;
    border-color: var(--dm-navy-hover) !important;
    color: #FFFFFF !important;
}

[class*="st-key-dm_nav_cta"] button span,
[class*="st-key-dm_nav_cta"] button p {
    color: #FFFFFF !important;
}

/* Sidebar navigation items */
[class*="st-key-dm_nav_item"] button,
[class*="st-key-dm_nav_active"] button {
    border-radius: var(--dm-radius-sm) !important;
    font-size: 0.85rem !important;
    padding: 0.46rem 0.65rem !important;
    justify-content: flex-start !important;
    text-align: left !important;
    box-shadow: none !important;
    min-height: 2.35rem !important;
    transition: background-color 0.12s ease, color 0.12s ease;
}

[class*="st-key-dm_nav_item"] button {
    background-color: transparent !important;
    border: 1px solid transparent !important;
    color: var(--dm-text-secondary) !important;
    font-weight: 500 !important;
}

[class*="st-key-dm_nav_item"] button:hover {
    background-color: var(--dm-surface-subtle) !important;
    color: var(--dm-text) !important;
    border-color: transparent !important;
}

[class*="st-key-dm_nav_item"] button p {
    color: var(--dm-text-secondary) !important;
}

[class*="st-key-dm_nav_item"] button:hover p {
    color: var(--dm-text) !important;
}

[class*="st-key-dm_nav_active"] button {
    background-color: var(--dm-accent-soft) !important;
    border: 1px solid var(--dm-accent-border) !important;
    color: var(--dm-accent-hover) !important;
    font-weight: 600 !important;
}

[class*="st-key-dm_nav_active"] button p,
[class*="st-key-dm_nav_active"] button span[data-testid="stIconMaterial"] {
    color: var(--dm-accent-hover) !important;
}

/* Sidebar footer card */
.dm-sidebar-footer {
    margin-top: 0.75rem;
    padding: 0.75rem 0.8rem;
    background-color: var(--dm-bg);
    border: 1px solid var(--dm-border);
    border-radius: 10px;
}

.dm-sidebar-footer-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 0.75rem;
    color: var(--dm-text-muted);
    line-height: 1.5;
}

.dm-sidebar-footer-row + .dm-sidebar-footer-row {
    margin-top: 0.3rem;
}

.dm-sidebar-version {
    font-weight: 600;
    color: var(--dm-text);
    font-variant-numeric: tabular-nums;
}

.dm-sidebar-status {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    font-size: 0.72rem;
    font-weight: 500;
    color: var(--dm-amber-text);
    margin-top: 0.45rem;
    padding-top: 0.45rem;
    border-top: 1px solid var(--dm-border);
    width: 100%;
}

.dm-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    display: inline-block;
    flex-shrink: 0;
}

.dm-dot-amber { background-color: var(--dm-amber-dot); }
.dm-dot-blue { background-color: var(--dm-accent); }
.dm-dot-slate { background-color: #94A3B8; }

/* Page header */
.dm-page-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 1rem;
    padding-bottom: 1.15rem;
    margin-bottom: 1.1rem;
    border-bottom: 1px solid var(--dm-border);
    flex-wrap: wrap;
}

.dm-page-title {
    margin: 0 !important;
    font-size: 1.6rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.025em !important;
    color: var(--dm-text) !important;
    line-height: 1.25 !important;
}

.dm-page-subtitle {
    margin: 0.35rem 0 0 0 !important;
    font-size: 0.92rem !important;
    font-weight: 400 !important;
    color: var(--dm-text-secondary) !important;
    line-height: 1.5 !important;
}

/* Status badges */
.dm-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.38rem;
    padding: 0.25rem 0.65rem;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 600;
    line-height: 1.2;
    white-space: nowrap;
    letter-spacing: 0.01em;
}

.dm-badge-neutral {
    background-color: var(--dm-surface-subtle);
    color: var(--dm-text-secondary);
    border: 1px solid var(--dm-border);
}

.dm-badge-amber {
    background-color: var(--dm-amber-bg);
    color: var(--dm-amber-text);
    border: 1px solid var(--dm-amber-border);
}

.dm-badge-blue {
    background-color: var(--dm-accent-soft);
    color: var(--dm-accent-hover);
    border: 1px solid var(--dm-accent-border);
}

/* SaaS cards built on native st.container(border=True, key="dm_card_*") */
[class*="st-key-dm_card"] {
    background-color: var(--dm-surface) !important;
    border: 1px solid var(--dm-border) !important;
    border-radius: var(--dm-radius-md) !important;
    padding: 1.15rem 1.25rem !important;
    box-shadow: var(--dm-shadow-xs) !important;
}

/* Section header inside cards */
.dm-card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    margin-bottom: 0.2rem;
    flex-wrap: wrap;
}

.dm-card-title {
    font-size: 0.94rem;
    font-weight: 600;
    color: var(--dm-text);
    letter-spacing: -0.01em;
    margin: 0;
}

.dm-card-desc {
    font-size: 0.82rem;
    color: var(--dm-text-muted);
    line-height: 1.5;
    margin: 0.15rem 0 0.75rem 0;
}

/* File uploader styling */
[data-testid="stFileUploaderDropzone"] {
    background-color: var(--dm-bg) !important;
    border: 1.5px dashed var(--dm-border-strong) !important;
    border-radius: 10px !important;
    padding: 1.1rem 1.25rem !important;
    transition: border-color 0.15s ease, background-color 0.15s ease;
}

[data-testid="stFileUploaderDropzone"]:hover {
    border-color: var(--dm-accent) !important;
    background-color: var(--dm-accent-soft) !important;
}

[data-testid="stFileUploaderDropzoneInstructions"] div,
[data-testid="stFileUploaderDropzoneInstructions"] span,
[data-testid="stFileUploaderDropzoneInstructions"] small {
    color: var(--dm-text-secondary) !important;
}

[data-testid="stFileUploaderDropzone"] button {
    background-color: var(--dm-surface) !important;
    color: var(--dm-text) !important;
    border: 1px solid var(--dm-border-strong) !important;
    border-radius: var(--dm-radius-sm) !important;
    font-size: 0.8rem !important;
    font-weight: 500 !important;
    padding: 0.35rem 0.75rem !important;
}

[data-testid="stFileUploaderDropzone"] button:hover {
    border-color: var(--dm-navy) !important;
    background-color: var(--dm-surface-subtle) !important;
}

/* Format metadata row beneath uploader */
.dm-meta-strip {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.5rem 1.15rem;
    margin-top: 0.7rem;
    padding-top: 0.65rem;
    border-top: 1px solid var(--dm-border);
    font-size: 0.76rem;
    color: var(--dm-text-muted);
}

.dm-meta-strip strong {
    color: var(--dm-text-secondary);
    font-weight: 600;
}

/* Staged file notice bar */
.dm-staged-bar {
    display: flex;
    align-items: flex-start;
    gap: 0.65rem;
    margin-top: 0.65rem;
    padding: 0.7rem 0.85rem;
    background-color: var(--dm-amber-bg);
    border: 1px solid var(--dm-amber-border);
    border-radius: var(--dm-radius-sm);
    font-size: 0.8rem;
    color: var(--dm-amber-text);
    line-height: 1.45;
}

.dm-staged-bar strong {
    color: #78350F;
}

/* Empty state component */
.dm-empty {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 1.55rem 1.15rem;
    background-color: var(--dm-bg);
    border: 1px dashed var(--dm-border-strong);
    border-radius: 10px;
}

.dm-empty-lg {
    padding: 2.6rem 1.5rem;
}

.dm-empty-icon {
    width: 38px;
    height: 38px;
    border-radius: 10px;
    background-color: var(--dm-surface);
    border: 1px solid var(--dm-border);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 0.75rem;
    color: var(--dm-text-muted);
    box-shadow: var(--dm-shadow-xs);
}

.dm-empty-title {
    font-size: 0.88rem;
    font-weight: 600;
    color: var(--dm-text);
    margin: 0 0 0.25rem 0;
}

.dm-empty-desc {
    font-size: 0.8rem;
    color: var(--dm-text-muted);
    line-height: 1.5;
    max-width: 380px;
    margin: 0;
}

/* Chat empty welcome block */
.dm-chat-welcome {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    padding: 1.9rem 1.25rem 1.4rem 1.25rem;
    background-color: var(--dm-bg);
    border: 1px solid var(--dm-border);
    border-radius: 10px;
    margin-bottom: 0.85rem;
}

.dm-chat-welcome-icon {
    width: 42px;
    height: 42px;
    border-radius: 11px;
    background-color: var(--dm-navy);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 0.85rem;
    box-shadow: var(--dm-shadow-sm);
}

.dm-chat-welcome-title {
    font-size: 1rem;
    font-weight: 600;
    color: var(--dm-text);
    letter-spacing: -0.015em;
    margin: 0 0 0.35rem 0;
}

.dm-chat-welcome-desc {
    font-size: 0.82rem;
    color: var(--dm-text-secondary);
    line-height: 1.55;
    max-width: 460px;
    margin: 0;
}

.dm-prompt-label {
    font-size: 0.7rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--dm-text-muted);
    margin: 1.15rem 0 0.5rem 0;
}

.dm-prompt-row {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 0.45rem;
}

.dm-prompt-chip {
    display: inline-flex;
    align-items: center;
    padding: 0.34rem 0.72rem;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 500;
    color: var(--dm-text-secondary);
    background-color: var(--dm-surface);
    border: 1px solid var(--dm-border);
}

/* Subtle integration notice inside chat */
.dm-chat-notice {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    font-size: 0.75rem;
    color: var(--dm-text-muted);
    margin-top: 0.55rem;
}

/* Chat message differentiation */
[data-testid="stChatMessage"] {
    padding: 0.85rem 1rem !important;
    border-radius: 10px !important;
    border: 1px solid var(--dm-border) !important;
    background-color: var(--dm-surface) !important;
    margin-bottom: 0.55rem !important;
}

[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background-color: var(--dm-accent-soft) !important;
    border-color: var(--dm-accent-border) !important;
}

[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
    background-color: var(--dm-surface) !important;
    border-color: var(--dm-border) !important;
    border-left: 3px solid var(--dm-amber-dot) !important;
}

[data-testid="stChatMessage"] p {
    color: var(--dm-text) !important;
    font-size: 0.88rem !important;
    line-height: 1.55 !important;
}

/* Chat input bar */
[data-testid="stChatInput"] {
    background-color: var(--dm-surface) !important;
    border: 1px solid var(--dm-border-strong) !important;
    border-radius: 10px !important;
    box-shadow: var(--dm-shadow-xs) !important;
}

[data-testid="stChatInput"]:focus-within {
    border-color: var(--dm-accent) !important;
    box-shadow: 0 0 0 3px rgba(29, 78, 216, 0.1) !important;
}

[data-testid="stChatInput"] textarea {
    color: var(--dm-text) !important;
    font-size: 0.86rem !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: var(--dm-text-muted) !important;
}

[data-testid="stChatInputSubmitButton"] {
    background-color: var(--dm-navy) !important;
    color: #FFFFFF !important;
    border-radius: 7px !important;
}

[data-testid="stChatInputSubmitButton"]:hover {
    background-color: var(--dm-navy-hover) !important;
}

/* Document information metadata rows */
.dm-kv-list {
    display: flex;
    flex-direction: column;
    margin-top: 0.35rem;
}

.dm-kv-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    padding: 0.58rem 0;
    border-bottom: 1px solid var(--dm-border);
    font-size: 0.82rem;
}

.dm-kv-row:last-child {
    border-bottom: none;
    padding-bottom: 0.15rem;
}

.dm-kv-label {
    color: var(--dm-text-muted);
    font-weight: 500;
    flex-shrink: 0;
}

.dm-kv-value {
    color: var(--dm-text);
    font-weight: 500;
    text-align: right;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    max-width: 190px;
}

.dm-kv-empty {
    color: #94A3B8;
    font-weight: 400;
}

/* Compact workflow steps (Getting Started card) */
.dm-step-list {
    display: flex;
    flex-direction: column;
    gap: 0.65rem;
    margin-top: 0.35rem;
}

.dm-step-item {
    display: flex;
    align-items: flex-start;
    gap: 0.65rem;
}

.dm-step-num {
    width: 22px;
    height: 22px;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.72rem;
    font-weight: 700;
    flex-shrink: 0;
    margin-top: 0.08rem;
}

.dm-step-num-active {
    background-color: var(--dm-navy);
    color: #FFFFFF;
}

.dm-step-num-planned {
    background-color: var(--dm-surface-subtle);
    color: var(--dm-text-muted);
    border: 1px solid var(--dm-border);
}

.dm-step-body {
    flex: 1;
    min-width: 0;
}

.dm-step-title-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
}

.dm-step-title {
    font-size: 0.82rem;
    font-weight: 600;
    color: var(--dm-text);
}

.dm-step-tag {
    font-size: 0.68rem;
    font-weight: 600;
    color: var(--dm-text-muted);
    background-color: var(--dm-surface-subtle);
    padding: 0.1rem 0.42rem;
    border-radius: 999px;
}

.dm-step-tag-ready {
    color: var(--dm-accent-hover);
    background-color: var(--dm-accent-soft);
}

.dm-step-desc {
    font-size: 0.76rem;
    color: var(--dm-text-muted);
    line-height: 1.4;
    margin-top: 0.12rem;
}

/* Info callout footnote */
.dm-footnote {
    margin-top: 0.75rem;
    padding: 0.6rem 0.75rem;
    background-color: var(--dm-bg);
    border: 1px solid var(--dm-border);
    border-radius: 8px;
    font-size: 0.75rem;
    color: var(--dm-text-muted);
    line-height: 1.45;
}

/* Standard secondary buttons inside main content */
[data-testid="stMain"] button[kind="secondary"] {
    background-color: var(--dm-surface) !important;
    color: var(--dm-text) !important;
    border: 1px solid var(--dm-border-strong) !important;
    border-radius: var(--dm-radius-sm) !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    box-shadow: var(--dm-shadow-xs) !important;
}

[data-testid="stMain"] button[kind="secondary"]:hover {
    background-color: var(--dm-surface-subtle) !important;
    border-color: var(--dm-navy) !important;
}

[data-testid="stMain"] button[kind="primary"] {
    background-color: var(--dm-navy) !important;
    color: #FFFFFF !important;
    border: 1px solid var(--dm-navy) !important;
    border-radius: var(--dm-radius-sm) !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
}

[data-testid="stMain"] button[kind="primary"]:hover {
    background-color: var(--dm-navy-hover) !important;
}

[data-testid="stMain"] button[kind="primary"] p {
    color: #FFFFFF !important;
}

/* Toggle labels and text in Settings */
[data-testid="stMain"] [data-testid="stToggle"] label,
[data-testid="stMain"] [data-testid="stToggle"] p {
    color: var(--dm-text) !important;
    font-size: 0.84rem !important;
}

/* Architecture cards on About page */
.dm-arch-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.75rem;
    margin-top: 0.5rem;
}

@media (max-width: 960px) {
    .dm-arch-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}

.dm-arch-item {
    padding: 0.85rem;
    background-color: var(--dm-bg);
    border: 1px solid var(--dm-border);
    border-radius: 10px;
}

.dm-arch-num {
    font-size: 0.7rem;
    font-weight: 700;
    color: var(--dm-accent);
    letter-spacing: 0.04em;
    margin-bottom: 0.3rem;
}

.dm-arch-title {
    font-size: 0.85rem;
    font-weight: 600;
    color: var(--dm-text);
    margin-bottom: 0.2rem;
}

.dm-arch-path {
    font-size: 0.71rem;
    color: var(--dm-text-muted);
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    margin-bottom: 0.35rem;
    word-break: break-word;
}

.dm-arch-desc {
    font-size: 0.76rem;
    color: var(--dm-text-secondary);
    line-height: 1.45;
}

/* Tech stack chips */
.dm-tech-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    margin-top: 0.45rem;
}

.dm-tech-chip {
    display: inline-flex;
    align-items: center;
    padding: 0.28rem 0.65rem;
    border-radius: 7px;
    font-size: 0.77rem;
    font-weight: 500;
    color: var(--dm-text);
    background-color: var(--dm-bg);
    border: 1px solid var(--dm-border);
}

/* Library staged row */
.dm-doc-row {
    display: grid;
    grid-template-columns: 2.2fr 0.7fr 0.8fr 1fr 1.2fr;
    gap: 0.75rem;
    align-items: center;
    padding: 0.7rem 0.85rem;
    border-bottom: 1px solid var(--dm-border);
    font-size: 0.82rem;
    color: var(--dm-text);
}

.dm-doc-row-head {
    background-color: var(--dm-bg);
    border-radius: 8px 8px 0 0;
    border: 1px solid var(--dm-border);
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--dm-text-muted);
}

.dm-doc-row-body {
    border-left: 1px solid var(--dm-border);
    border-right: 1px solid var(--dm-border);
    border-radius: 0 0 8px 8px;
}

.dm-doc-name {
    font-weight: 600;
    color: var(--dm-text);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.dm-doc-item-card {
    display: flex;
    flex-direction: column;
    gap: 0.25rem;
    padding: 0.55rem 0.65rem;
    background-color: var(--dm-bg);
    border: 1px solid var(--dm-border);
    border-radius: 8px;
    min-width: 0;
}

.dm-doc-item-top {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    min-width: 0;
}

.dm-doc-item-meta {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.35rem 0.6rem;
    font-size: 0.74rem;
    color: var(--dm-text-muted);
}

.dm-pdf-pill {
    display: inline-flex;
    align-items: center;
    padding: 0.1rem 0.38rem;
    border-radius: 5px;
    font-size: 0.66rem;
    font-weight: 700;
    letter-spacing: 0.03em;
    color: var(--dm-accent-hover);
    background-color: var(--dm-accent-soft);
    border: 1px solid var(--dm-accent-border);
    flex-shrink: 0;
}

.dm-doc-lib-meta {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.4rem 0.9rem;
    font-size: 0.78rem;
    color: var(--dm-text-secondary);
}

@media (max-width: 960px) {
    .dm-doc-row {
        grid-template-columns: 1.5fr 0.7fr 0.9fr;
    }
}

.dm-session-card {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    padding: 0.85rem 1rem;
    background-color: var(--dm-bg);
    border: 1px solid var(--dm-border);
    border-radius: 10px;
    margin-bottom: 0.75rem;
    flex-wrap: wrap;
}

.dm-session-title {
    font-size: 0.88rem;
    font-weight: 600;
    color: var(--dm-text);
}

.dm-session-meta {
    font-size: 0.77rem;
    color: var(--dm-text-muted);
    margin-top: 0.15rem;
}

/* Extraction summary metrics */
.dm-metric-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.65rem;
    margin: 0.65rem 0 0.75rem 0;
}

@media (max-width: 900px) {
    .dm-metric-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}

.dm-metric-card {
    background-color: var(--dm-bg);
    border: 1px solid var(--dm-border);
    border-radius: 9px;
    padding: 0.65rem 0.75rem;
}

.dm-metric-label {
    font-size: 0.7rem;
    font-weight: 600;
    color: var(--dm-text-muted);
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 0.2rem;
}

.dm-metric-value {
    font-size: 1.15rem;
    font-weight: 700;
    color: var(--dm-text);
    font-variant-numeric: tabular-nums;
    line-height: 1.25;
}

/* Expandable extracted-page viewer */
[data-testid="stMain"] [data-testid="stExpander"] {
    border: 1px solid var(--dm-border) !important;
    border-radius: 9px !important;
    background-color: var(--dm-surface) !important;
    margin-bottom: 0.45rem !important;
}

[data-testid="stMain"] [data-testid="stExpander"] summary {
    font-size: 0.84rem !important;
    font-weight: 500 !important;
    color: var(--dm-text) !important;
}

[data-testid="stMain"] [data-testid="stCode"],
[data-testid="stMain"] [data-testid="stCode"] pre {
    background-color: var(--dm-bg) !important;
    color: var(--dm-text) !important;
    border: 1px solid var(--dm-border) !important;
    border-radius: 8px !important;
    font-size: 0.82rem !important;
    line-height: 1.55 !important;
}
</style>
"""


def apply_custom_styles() -> None:
    """Inject the DocuMind design system stylesheet into the Streamlit page."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
