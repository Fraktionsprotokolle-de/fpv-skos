from collections import Counter
from datetime import date
from pathlib import Path
from shutil import copyfile
from rdflib import Graph, RDF, Namespace, Literal
from urllib.parse import quote
from html import escape

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
ASSETS_SRC_DIR = SCRIPT_DIR / "assets"

TTL_PATH = REPO_ROOT / "src" / "fpv.ttl"
DOCS_DIR = REPO_ROOT / "docs"
ASSETS_OUT_DIR = DOCS_DIR / "assets"
ID_DIR = DOCS_DIR / "id"

DOCS_DIR.mkdir(exist_ok=True)
ASSETS_OUT_DIR.mkdir(exist_ok=True)
ID_DIR.mkdir(exist_ok=True)

g = Graph()
g.parse(TTL_PATH, format="turtle")

SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")

GERMAN_MONTHS = (
    "Januar", "Februar", "M\u00e4rz", "April", "Mai", "Juni",
    "Juli", "August", "September", "Oktober", "November", "Dezember",
)

today = date.today()
BUILD_DATE_DE = f"{today.day}. {GERMAN_MONTHS[today.month - 1]} {today.year}"

# Official entityType metadata (matching src/Readme-fuer-fpv.md)
ENTITY_TYPES = [
    ("org",   "Organisationen & Institutionen"),
    ("news",  "Medien"),
    ("pol",   "Parteien & pol. Gruppen"),
    ("com",   "Unternehmen"),
    ("law",   "Gesetze & Rechtsnormen"),
    ("topic", "Sachbegriffe"),
]
ENTITY_TYPE_LABELS = dict(ENTITY_TYPES)

# ---------------------------------------------------------------------------
# Shared stylesheet (aligned with docs.fraktionsprotokolle.de / KGParl theme)
# ---------------------------------------------------------------------------

STYLESHEET_CSS = """/* Fraktionsprotokolle Vokabular (FPV) – KGParl Web Theme
   Angelehnt an https://docs.fraktionsprotokolle.de */

:root {
  --kg-primary: #4d7310;
  --kg-primary-hover: #3d5c0d;
  --kg-primary-light: rgba(77, 115, 16, 0.10);
  --kg-primary-tint: #f5f7f0;
  --kg-primary-on-dark: #8cc63f;
  --kg-secondary: #2c3e50;
  --kg-secondary-dark: #1a252f;
  --kg-bg: #faf9f7;
  --kg-bg-alt: #f3f2ef;
  --kg-text: #2b2b2b;
  --kg-muted: #666666;
  --kg-border: #e0e0e0;
  --kg-table-border: #d8d6d0;
  --kg-nav-h: 2.75rem;
}

* {
  box-sizing: border-box;
}

html {
  background: var(--kg-bg);
  scroll-behavior: smooth;
}

@media (prefers-reduced-motion: reduce) {
  html {
    scroll-behavior: auto;
  }
}

body {
  font-family: "Source Sans 3", "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, Arial, sans-serif;
  font-size: 16px;
  line-height: 1.6;
  color: var(--kg-text);
  background: var(--kg-bg);
  margin: 0;
  padding: 0;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

a {
  color: var(--kg-primary);
}

a:hover {
  color: var(--kg-primary-hover);
}

h1, h2, h3, h4, h5, h6 {
  color: var(--kg-secondary);
  font-weight: 600;
}

h1 {
  font-size: 2rem;
  line-height: 1.25;
  border-bottom: 2px solid var(--kg-primary);
  padding-bottom: 0.25em;
  margin: 0 0 0.8em 0;
}

h2 {
  font-size: 1.35rem;
  line-height: 1.3;
  border-bottom: 1px solid var(--kg-border);
  padding-bottom: 0.2em;
  margin: 1.8em 0 0.6em 0;
}

section[id], h1[id], h2[id], h3[id] {
  scroll-margin-top: calc(var(--kg-nav-h) + 1.2rem);
}

code {
  font-family: Consolas, "Courier New", ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.9em;
  background: #f3f3f3;
  padding: 0.1em 0.35em;
  border-radius: 3px;
}

/* -------------------------------------------------------------------------
   1. Top Service Bar, 2. Brand Header & 3. Sticky Navigation Bar
   ------------------------------------------------------------------------- */

.web-service-bar {
  background: var(--kg-secondary);
  color: rgba(255, 255, 255, 0.85);
  font-size: 0.78rem;
  min-height: 2.1rem;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding: 0.25rem 1.8rem;
  gap: 1.1rem;
}

.web-service-bar a {
  color: rgba(255, 255, 255, 0.85);
  text-decoration: none;
}

.web-service-bar a:hover {
  color: #ffffff;
  text-decoration: underline;
}

header.web-header-main {
  background: var(--kg-bg);
  border-bottom: 1px solid var(--kg-border);
  padding: 1.15rem 1.8rem;
}

.web-brand {
  display: inline-flex;
  align-items: center;
  gap: 1.15rem;
  text-decoration: none;
  color: inherit;
}

.web-brand:hover {
  color: inherit;
}

.web-brand-logo {
  height: 3.6rem;
  width: auto;
  display: block;
}

.web-brand-divider {
  align-self: stretch;
  width: 1px;
  min-height: 3.6rem;
  background: var(--kg-border);
}

.web-brand-project {
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 0.28rem;
}

.web-brand-wordmark {
  font-size: 2.15rem;
  font-weight: 700;
  letter-spacing: -0.03em;
  line-height: 1;
  white-space: nowrap;
}

.web-brand-base {
  color: var(--kg-secondary);
}

.web-brand-accent {
  color: var(--kg-primary);
}

.web-brand-tagline {
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.13em;
  line-height: 1.2;
  text-transform: uppercase;
  color: var(--kg-primary);
  white-space: nowrap;
}

nav.web-nav-bar {
  position: sticky;
  top: 0;
  z-index: 100;
  background: var(--kg-primary);
  color: #ffffff;
  min-height: var(--kg-nav-h);
  display: flex;
  align-items: stretch;
  flex-wrap: wrap;
  padding: 0 1.4rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
}

nav.web-nav-bar a {
  color: rgba(255, 255, 255, 0.94);
  text-decoration: none;
  font-size: 0.91rem;
  font-weight: 500;
  padding: 0.6rem 1.05rem;
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  white-space: nowrap;
  transition: background-color 0.14s, color 0.14s;
}

nav.web-nav-bar a:hover {
  color: #ffffff;
  background: rgba(0, 0, 0, 0.14);
}

nav.web-nav-bar a.aktiv {
  color: #ffffff;
  background: rgba(0, 0, 0, 0.18);
  box-shadow: inset 0 -3px 0 rgba(255, 255, 255, 0.75);
  font-weight: 600;
}

nav.web-nav-bar .web-nav-spacer {
  flex: 1 1 auto;
}

nav.web-nav-bar .nav-ext {
  font-size: 0.86rem;
  opacity: 0.92;
}

nav.web-nav-bar .nav-ext:hover {
  opacity: 1;
}

/* -------------------------------------------------------------------------
   4. Two-column Web Layout (Sidebar + Main)
   ------------------------------------------------------------------------- */

.web-layout {
  display: block;
  flex: 1 0 auto;
}

aside.web-sidebar {
  background: var(--kg-bg-alt);
  border-bottom: 1px solid var(--kg-border);
  padding: 1.15rem 1.2rem 1.4rem;
}

main.web-main {
  background: #ffffff;
  padding: 1.8rem 2.4rem 3.5rem;
}

main.web-main > * {
  max-width: 54rem;
}

@media screen and (min-width: 1100px) {
  .web-layout {
    display: flex;
    align-items: stretch;
  }

  aside.web-sidebar {
    position: sticky;
    top: var(--kg-nav-h);
    align-self: flex-start;
    flex: 0 0 19.5rem;
    width: 19.5rem;
    max-height: calc(100vh - var(--kg-nav-h));
    overflow-y: auto;
    border-bottom: 0;
    border-right: 1px solid var(--kg-border);
    padding: 1.3rem 1.1rem 2rem;
    font-size: 0.88rem;
  }

  main.web-main {
    flex: 1 1 auto;
    min-width: 0;
    padding: 2rem 3rem 4rem;
    min-height: calc(100vh - var(--kg-nav-h));
    border-left: 1px solid var(--kg-border);
    margin-left: -1px;
  }

  main.web-main > * {
    max-width: 54rem;
    margin-left: auto;
    margin-right: auto;
  }
}

/* -------------------------------------------------------------------------
   Callout, Breadcrumb & Back-to-top
   ------------------------------------------------------------------------- */

.web-hinweis {
  background: var(--kg-primary-tint);
  border: 1px solid #d5e0c2;
  border-left: 4px solid var(--kg-primary);
  border-radius: 3px;
  padding: 0.78em 1.05em;
  margin: 0 auto 1.6em;
  font-size: 0.94rem;
  color: #2f3b1e;
}

.web-hinweis a {
  color: var(--kg-primary);
  font-weight: 600;
}

.web-hinweis a:hover {
  color: var(--kg-primary-hover);
}

.breadcrumb {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.35rem;
  font-size: 0.84rem;
  color: var(--kg-muted);
  margin: 0 0 0.75rem 0;
}

.breadcrumb a {
  color: var(--kg-primary);
  text-decoration: none;
}

.breadcrumb a:hover {
  text-decoration: underline;
}

.breadcrumb-sep {
  color: #b5b2aa;
}

.web-nach-oben {
  text-align: right;
  margin: 2.2em 0 0.4em;
}

.web-nach-oben a {
  display: inline-flex;
  align-items: center;
  gap: 0.3em;
  font-size: 0.84rem;
  font-weight: 500;
  color: var(--kg-primary);
  background: var(--kg-bg);
  border: 1px solid var(--kg-table-border);
  border-radius: 4px;
  padding: 0.25em 0.75em;
  text-decoration: none;
  transition: background-color 0.12s, border-color 0.12s;
}

.web-nach-oben a:hover {
  background: #f2f6ea;
  border-color: var(--kg-primary);
  color: var(--kg-primary-hover);
}

/* -------------------------------------------------------------------------
   Sidebar Navigation & Controls
   ------------------------------------------------------------------------- */

.sidebar-block {
  margin-bottom: 1.35rem;
  padding-bottom: 1.2rem;
  border-bottom: 1px solid #e4e2dc;
}

.sidebar-block:last-child {
  margin-bottom: 0;
  padding-bottom: 0;
  border-bottom: 0;
}

.sidebar-title {
  font-size: 0.71rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.09em;
  color: var(--kg-muted);
  margin: 0 0 0.55rem 0;
}

/* Search field with icon & clear button */

.search-wrap {
  position: relative;
  display: flex;
  align-items: center;
}

.search-icon {
  position: absolute;
  left: 0.65rem;
  width: 0.95rem;
  height: 0.95rem;
  color: #8b8982;
  pointer-events: none;
}

input[type="search"] {
  width: 100%;
  padding: 0.48rem 2rem 0.48rem 2.05rem;
  font-size: 0.9rem;
  border: 1px solid #cfcdc7;
  border-radius: 4px;
  font-family: inherit;
  color: var(--kg-text);
  background: #ffffff;
  transition: border-color 0.14s, box-shadow 0.14s;
}

input[type="search"]::-webkit-search-cancel-button {
  -webkit-appearance: none;
  appearance: none;
}

input[type="search"]:focus {
  outline: none;
  border-color: var(--kg-primary);
  box-shadow: 0 0 0 2px var(--kg-primary-light);
}

.search-clear {
  position: absolute;
  right: 0.45rem;
  border: 0;
  background: transparent;
  color: var(--kg-muted);
  font-size: 1rem;
  line-height: 1;
  width: 1.4rem;
  height: 1.4rem;
  border-radius: 3px;
  cursor: pointer;
  display: none;
  align-items: center;
  justify-content: center;
}

.search-clear:hover {
  background: var(--kg-bg-alt);
  color: var(--kg-secondary);
}

.search-clear.visible {
  display: inline-flex;
}

.search-scope {
  display: none;
  margin-top: 0.45rem;
  padding: 0.35rem 0.55rem;
  background: var(--kg-primary-tint);
  border: 1px solid #d5e0c2;
  border-left: 3px solid var(--kg-primary);
  border-radius: 3px;
  font-size: 0.78rem;
  color: #2f3b1e;
  align-items: center;
  justify-content: space-between;
  gap: 0.4rem;
}

.search-scope.visible {
  display: flex;
}

.search-scope-text {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.search-scope button {
  flex-shrink: 0;
  border: 0;
  background: transparent;
  color: var(--kg-primary);
  font-family: inherit;
  font-size: 0.76rem;
  font-weight: 700;
  cursor: pointer;
  padding: 0.1rem 0.25rem;
  border-radius: 2px;
}

.search-scope button:hover {
  background: rgba(77, 115, 16, 0.12);
  color: var(--kg-primary-hover);
}

/* Toggle switch: Alle Konzepte anzeigen */

.toggle-row {
  margin-top: 0.75rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.6rem;
  cursor: pointer;
  user-select: none;
  padding: 0.42rem 0.55rem;
  border-radius: 4px;
  background: rgba(255, 255, 255, 0.65);
  border: 1px solid #e2e0da;
  transition: background-color 0.12s, border-color 0.12s;
}

.toggle-row:hover {
  background: #ffffff;
  border-color: #cfcdc7;
}

.toggle-label {
  font-size: 0.84rem;
  font-weight: 500;
  color: var(--kg-secondary);
}

.toggle-switch {
  position: relative;
  flex-shrink: 0;
  width: 2.15rem;
  height: 1.2rem;
}

.toggle-switch input {
  opacity: 0;
  width: 0;
  height: 0;
  position: absolute;
}

.toggle-slider {
  position: absolute;
  inset: 0;
  background: #c9c7c0;
  border-radius: 999px;
  transition: background-color 0.16s;
}

.toggle-slider::before {
  content: "";
  position: absolute;
  left: 0.15rem;
  top: 0.15rem;
  width: 0.9rem;
  height: 0.9rem;
  border-radius: 50%;
  background: #ffffff;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.2);
  transition: transform 0.16s;
}

.toggle-switch input:checked + .toggle-slider {
  background: var(--kg-primary);
}

.toggle-switch input:checked + .toggle-slider::before {
  transform: translateX(0.95rem);
}

.toggle-switch input:focus-visible + .toggle-slider {
  outline: 2px solid var(--kg-primary);
  outline-offset: 2px;
}

/* Faceted Entity-Type navigation list in sidebar */

.type-nav {
  display: flex;
  flex-direction: column;
  gap: 0.18rem;
}

.type-nav button {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.45rem;
  padding: 0.34rem 0.55rem;
  border: 1px solid transparent;
  border-left: 3px solid transparent;
  border-radius: 3px;
  background: transparent;
  color: var(--kg-text);
  font-family: inherit;
  font-size: 0.84rem;
  text-align: left;
  cursor: pointer;
  transition: background-color 0.12s, color 0.12s, border-color 0.12s;
}

.type-nav button:hover {
  background: rgba(255, 255, 255, 0.78);
  color: var(--kg-primary);
}

.type-nav button.active {
  background: #ffffff;
  border-color: #e2e0da;
  border-left-color: var(--kg-primary);
  color: var(--kg-primary);
  font-weight: 600;
}

.type-nav-left {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  min-width: 0;
}

.type-nav-name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.type-dot {
  width: 0.52rem;
  height: 0.52rem;
  border-radius: 50%;
  flex-shrink: 0;
  background: var(--kg-secondary);
}

.type-dot-org   { background: #2b6cb0; }
.type-dot-com   { background: #1d7a62; }
.type-dot-news  { background: #b7791f; }
.type-dot-topic { background: #5a4fcf; }
.type-dot-law   { background: #b84a27; }
.type-dot-pol   { background: #4d7310; }

.type-nav-count {
  font-size: 0.76rem;
  font-variant-numeric: tabular-nums;
  color: var(--kg-muted);
  flex-shrink: 0;
}

.type-nav button.active .type-nav-count {
  color: var(--kg-primary);
}

.type-nav button.type-empty {
  opacity: 0.42;
}

/* Minimalist A-Z navigation in sidebar */

.az-nav {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 0.16rem;
}

.az-nav button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 1.75rem;
  padding: 0;
  font-family: inherit;
  font-size: 0.82rem;
  font-weight: 500;
  color: var(--kg-secondary);
  background: transparent;
  border: 1px solid transparent;
  border-radius: 3px;
  cursor: pointer;
  transition: background-color 0.12s, color 0.12s, border-color 0.12s;
}

.az-nav button:hover {
  background: #e6ecd9;
  color: var(--kg-primary);
}

.az-nav button.active {
  background: var(--kg-primary);
  color: #ffffff;
  font-weight: 600;
}

.az-nav button.az-empty {
  opacity: 0.28;
  pointer-events: none;
}

/* Detail page sidebar */

.sidebar-back {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  font-size: 0.86rem;
  font-weight: 600;
  color: var(--kg-primary);
  background: #ffffff;
  border: 1px solid var(--kg-table-border);
  border-radius: 4px;
  padding: 0.38rem 0.78rem;
  text-decoration: none;
  transition: background-color 0.12s, border-color 0.12s;
}

.sidebar-back:hover {
  background: #f2f6ea;
  border-color: var(--kg-primary);
  color: var(--kg-primary-hover);
}

.sidebar-meta {
  background: #ffffff;
  border: 1px solid var(--kg-border);
  border-radius: 3px;
  padding: 0.75rem 0.85rem;
  font-size: 0.84rem;
}

.sidebar-meta-row {
  margin-bottom: 0.6rem;
}

.sidebar-meta-row:last-child {
  margin-bottom: 0;
}

.sidebar-meta-label {
  display: block;
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--kg-muted);
  margin-bottom: 0.15rem;
}

.sidebar-uri {
  font-family: Consolas, "Courier New", ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.78rem;
  color: var(--kg-text);
  word-break: break-all;
}

.copy-uri-btn {
  margin-top: 0.45rem;
  font-family: inherit;
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--kg-primary);
  background: var(--kg-bg);
  border: 1px solid var(--kg-table-border);
  border-radius: 3px;
  padding: 0.22rem 0.6rem;
  cursor: pointer;
  transition: background-color 0.12s, border-color 0.12s;
}

.copy-uri-btn:hover {
  background: #f2f6ea;
  border-color: var(--kg-primary);
}

.sidebar-toc {
  list-style: none;
  margin: 0;
  padding: 0;
}

.sidebar-toc li {
  margin: 0.15rem 0;
}

.sidebar-toc a {
  display: block;
  padding: 0.22rem 0.45rem;
  border-radius: 3px;
  text-decoration: none;
  color: var(--kg-text);
  font-size: 0.85rem;
}

.sidebar-toc a:hover {
  color: var(--kg-primary);
  background: rgba(77, 115, 16, 0.08);
}

/* -------------------------------------------------------------------------
   Start Overview (Compact Landing View)
   ------------------------------------------------------------------------- */

.overview-section {
  margin-top: 1.5rem;
}

.overview-heading {
  font-size: 1.05rem;
  font-weight: 600;
  color: var(--kg-secondary);
  margin: 0 0 0.75rem 0;
  border: 0;
  padding: 0;
}

.type-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(15rem, 1fr));
  gap: 0.75rem;
}

.type-card {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
  padding: 0.85rem 1rem;
  background: var(--kg-bg);
  border: 1px solid #e4e2dc;
  border-left: 3px solid var(--kg-primary);
  border-radius: 4px;
  text-align: left;
  font-family: inherit;
  cursor: pointer;
  transition: background-color 0.14s, border-color 0.14s, transform 0.12s, box-shadow 0.14s;
}

.type-card:hover {
  background: #ffffff;
  border-color: #cfcdc7;
  box-shadow: 0 2px 8px rgba(44, 62, 80, 0.06);
  transform: translateY(-1px);
}

.type-card[data-type="org"]   { border-left-color: #2b6cb0; }
.type-card[data-type="com"]   { border-left-color: #1d7a62; }
.type-card[data-type="news"]  { border-left-color: #b7791f; }
.type-card[data-type="topic"] { border-left-color: #5a4fcf; }
.type-card[data-type="law"]   { border-left-color: #b84a27; }
.type-card[data-type="pol"]   { border-left-color: #4d7310; }

.type-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
}

.type-card-title {
  font-size: 0.94rem;
  font-weight: 600;
  color: var(--kg-secondary);
}

.type-card-count {
  font-size: 0.82rem;
  color: var(--kg-muted);
  font-variant-numeric: tabular-nums;
}

.type-card .badge {
  margin-left: 0;
}

.overview-az {
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem;
}

.overview-az button {
  min-width: 2rem;
  height: 2rem;
  padding: 0 0.45rem;
  font-family: inherit;
  font-size: 0.88rem;
  font-weight: 600;
  color: var(--kg-secondary);
  background: var(--kg-bg);
  border: 1px solid #e2e0da;
  border-radius: 3px;
  cursor: pointer;
  transition: background-color 0.12s, border-color 0.12s, color 0.12s;
}

.overview-az button:hover {
  background: #f2f6ea;
  border-color: var(--kg-primary);
  color: var(--kg-primary);
}

.overview-actions {
  margin-top: 1.5rem;
  padding-top: 1.15rem;
  border-top: 1px solid var(--kg-border);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.8rem;
}

.overview-hint {
  font-size: 0.88rem;
  color: var(--kg-muted);
}

.btn-primary-soft {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  font-family: inherit;
  font-size: 0.88rem;
  font-weight: 600;
  color: #ffffff;
  background: var(--kg-primary);
  border: 1px solid var(--kg-primary);
  border-radius: 4px;
  padding: 0.46rem 0.95rem;
  cursor: pointer;
  transition: background-color 0.12s, border-color 0.12s;
}

.btn-primary-soft:hover {
  background: var(--kg-primary-hover);
  border-color: var(--kg-primary-hover);
}

/* Results toolbar (when browsing/filtering concepts) */

.results-toolbar {
  display: none;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.65rem;
  padding: 0.6rem 0.85rem;
  margin-bottom: 1rem;
  background: var(--kg-bg);
  border: 1px solid #e4e2dc;
  border-radius: 4px;
  font-size: 0.86rem;
}

.results-toolbar.visible {
  display: flex;
}

.results-status {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.45rem;
  color: var(--kg-secondary);
}

.results-count {
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.filter-chip {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  padding: 0.12rem 0.5rem;
  background: #ffffff;
  border: 1px solid #d5e0c2;
  border-radius: 999px;
  font-size: 0.78rem;
  color: var(--kg-primary);
  font-weight: 600;
}

.filter-chip button {
  border: 0;
  background: transparent;
  color: var(--kg-primary);
  font-size: 0.95rem;
  line-height: 1;
  padding: 0;
  cursor: pointer;
}

.filter-chip button:hover {
  color: var(--kg-secondary);
}

.btn-ghost {
  font-family: inherit;
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--kg-secondary);
  background: #ffffff;
  border: 1px solid var(--kg-table-border);
  border-radius: 3px;
  padding: 0.25rem 0.65rem;
  cursor: pointer;
  transition: border-color 0.12s, color 0.12s, background-color 0.12s;
}

.btn-ghost:hover {
  border-color: var(--kg-primary);
  color: var(--kg-primary);
  background: #f2f6ea;
}

/* -------------------------------------------------------------------------
   Entity-Type Badges
   ------------------------------------------------------------------------- */

.badge {
  display: inline-block;
  padding: 0.12rem 0.5rem;
  font-family: Consolas, "Courier New", ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.76em;
  border-radius: 3px;
  margin-left: 0.45rem;
  font-weight: 600;
  vertical-align: middle;
  line-height: 1.4;
}

.sidebar-meta .badge {
  margin-left: 0;
}

.badge-org   { background: #e6f1fb; color: #0c447c; }
.badge-com   { background: #e1f5ee; color: #085041; }
.badge-news  { background: #faeeda; color: #633806; }
.badge-topic { background: #eeedfe; color: #3c3489; }
.badge-law   { background: #faece7; color: #712b13; }
.badge-pol   { background: #eaf3de; color: #27500a; }

/* -------------------------------------------------------------------------
   Index Concept List
   ------------------------------------------------------------------------- */

#concept-list {
  display: none;
}

#concept-list.visible {
  display: block;
}

.letter-group {
  margin-top: 1.6rem;
}

.letter-group:first-child {
  margin-top: 0.35rem;
}

.letter-heading {
  font-size: 1.4rem;
  font-weight: 600;
  color: var(--kg-secondary);
  border-bottom: 1px solid var(--kg-border);
  padding-bottom: 0.18em;
  margin: 0 0 0.2rem 0;
}

.concept {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 1rem;
  padding: 0.58rem 0.45rem;
  border-bottom: 1px solid #eceae4;
  transition: background-color 0.1s;
}

.concept:hover {
  background: var(--kg-bg);
}

.concept-main {
  flex: 1;
  min-width: 0;
}

.concept-title-row a {
  font-size: 0.98rem;
  font-weight: 500;
  color: var(--kg-secondary);
  text-decoration: none;
}

.concept-title-row a:hover {
  color: var(--kg-primary);
  text-decoration: underline;
}

.concept-id {
  font-family: Consolas, "Courier New", ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.78rem;
  color: var(--kg-muted);
  margin-top: 0.12rem;
}

.concept-uri {
  font-family: Consolas, "Courier New", ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.75rem;
  color: var(--kg-muted);
  opacity: 0;
  transition: opacity 0.14s;
  flex-shrink: 1;
  max-width: 34%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.concept:hover .concept-uri {
  opacity: 0.85;
}

.empty-state {
  display: none;
  background: var(--kg-bg);
  border: 1px solid var(--kg-border);
  border-radius: 4px;
  padding: 1.5rem;
  text-align: center;
  color: var(--kg-muted);
  margin: 1.2rem auto;
}

.empty-state-action {
  margin-top: 0.85rem;
}

/* -------------------------------------------------------------------------
   Detail Page Content
   ------------------------------------------------------------------------- */

.detail-uri {
  font-family: Consolas, "Courier New", ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.84rem;
  color: var(--kg-muted);
  margin: -0.45rem 0 1.4rem 0;
  word-break: break-all;
}

.detail-section {
  margin: 1.5rem 0;
}

.dl-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.96rem;
}

.dl-table td {
  padding: 0.5rem 0.65rem;
  border-bottom: 1px solid #e7e5df;
  vertical-align: top;
}

.dl-table tr:hover td {
  background: var(--kg-bg);
}

.dl-table td.lang {
  width: 3.2rem;
  font-family: Consolas, "Courier New", ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.82rem;
  color: var(--kg-muted);
  white-space: nowrap;
}

.ext-link {
  font-family: Consolas, "Courier New", ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.86rem;
  color: var(--kg-primary);
  text-decoration: none;
  word-break: break-all;
}

.ext-link:hover {
  color: var(--kg-primary-hover);
  text-decoration: underline;
}

.rel-link {
  font-weight: 500;
  color: var(--kg-primary);
  text-decoration: none;
}

.rel-link:hover {
  color: var(--kg-primary-hover);
  text-decoration: underline;
}

.id-mono {
  font-family: Consolas, "Courier New", ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.82rem;
  color: var(--kg-muted);
  margin-left: 0.45rem;
}

/* -------------------------------------------------------------------------
   5. Footer
   ------------------------------------------------------------------------- */

footer.web-fuss {
  background: var(--kg-secondary);
  color: rgba(255, 255, 255, 0.82);
  font-size: 0.86rem;
  padding: 1.3rem 1.8rem;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 0.6rem 1.5rem;
  border-top: 3px solid var(--kg-primary);
}

footer.web-fuss a {
  color: var(--kg-primary-on-dark);
  text-decoration: none;
}

footer.web-fuss a:hover {
  color: #ffffff;
  text-decoration: underline;
}

.web-fuss-links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem 1.2rem;
}

/* -------------------------------------------------------------------------
   Responsive & Print
   ------------------------------------------------------------------------- */

@media screen and (max-width: 760px) {
  .web-service-bar {
    padding: 0.25rem 1rem;
  }

  header.web-header-main {
    padding: 0.85rem 1rem;
  }

  .web-brand {
    gap: 0.7rem;
  }

  .web-brand-logo {
    height: 2.5rem;
  }

  .web-brand-divider {
    min-height: 2.5rem;
  }

  .web-brand-wordmark {
    font-size: 1.45rem;
  }

  .web-brand-tagline {
    display: none;
  }

  nav.web-nav-bar {
    padding: 0 0.4rem;
  }

  nav.web-nav-bar a {
    padding: 0.5rem 0.7rem;
    font-size: 0.86rem;
  }

  main.web-main {
    padding: 1.2rem 1.2rem 2.5rem;
  }

  .concept-uri {
    display: none;
  }

  .az-nav {
    grid-template-columns: repeat(9, 1fr);
  }
}

@media print {
  .web-service-bar,
  header.web-header-main,
  nav.web-nav-bar,
  aside.web-sidebar,
  footer.web-fuss,
  .web-hinweis,
  .web-nach-oben,
  .results-toolbar,
  .breadcrumb {
    display: none;
  }

  #concept-list {
    display: block !important;
  }

  #start-overview {
    display: none !important;
  }

  main.web-main {
    padding: 0;
    border: 0;
  }
}
"""


# ---------------------------------------------------------------------------
# Shared HTML chrome builders
# ---------------------------------------------------------------------------

def render_chrome_top(root_prefix: str, is_index: bool) -> str:
    """Render service bar, KGParl brand header, and sticky green nav bar."""
    home_href = f"{root_prefix}index.html"
    logo_href = f"{root_prefix}assets/logo.svg"
    aktiv_attr = ' class="aktiv" aria-current="page"' if is_index else ""
    home_click = ' onclick="resetView(event)"' if is_index else ""
    return f"""<div class="web-service-bar">
  <a href="https://kgparl.de/impressum/" target="_blank" rel="noopener">Impressum</a>
  <a href="https://kgparl.de/datenschutz/" target="_blank" rel="noopener">Datenschutz</a>
</div>
<header class="web-header-main">
  <a class="web-brand" href="{escape(home_href)}"{home_click}>
    <img class="web-brand-logo" src="{escape(logo_href)}" alt="Fraktionsprotokolle \u2013 KGParl">
    <span class="web-brand-divider" aria-hidden="true"></span>
    <span class="web-brand-project">
      <strong class="web-brand-wordmark"><span class="web-brand-base">Schlagwort</span><span class="web-brand-accent">vokabular</span></strong>
      <span class="web-brand-tagline">Kontrolliertes Vokabular (FPV \u00b7 SKOS)</span>
    </span>
  </a>
</header>
<nav class="web-nav-bar" aria-label="Navigation">
  <a href="{escape(home_href)}"{aktiv_attr}{home_click}>\u00dcbersicht</a>
  <a href="https://fraktionsprotokolle.de/" target="_blank" rel="noopener">fraktionsprotokolle.de \u2197</a>
  <span class="web-nav-spacer"></span>
  <a class="nav-ext" href="https://docs.fraktionsprotokolle.de/" target="_blank" rel="noopener">Editionsrichtlinien \u2197</a>
  <a class="nav-ext" href="https://github.com/Fraktionsprotokolle-de/fpv-skos/blob/main/src/fpv.ttl" target="_blank" rel="noopener">fpv.ttl \u2197</a>
</nav>"""


FOOTER_HTML = f"""<footer class="web-fuss">
  <span>Stand: {escape(BUILD_DATE_DE)} \u00b7 Fraktionsprotokolle Vokabular (FPV)</span>
  <span class="web-fuss-links">
    <a href="https://kgparl.de/impressum/" target="_blank" rel="noopener">Impressum</a>
    <a href="https://kgparl.de/datenschutz/" target="_blank" rel="noopener">Datenschutz</a>
    <a href="https://docs.fraktionsprotokolle.de/" target="_blank" rel="noopener">Editionsrichtlinien</a>
    <a href="https://fraktionsprotokolle.de/" target="_blank" rel="noopener">fraktionsprotokolle.de</a>
  </span>
</footer>"""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def write_assets() -> None:
    """Write shared stylesheet and copy KGParl logo SVG into docs/assets/."""
    (ASSETS_OUT_DIR / "style.css").write_text(STYLESHEET_CSS, encoding="utf-8")
    logo_src = ASSETS_SRC_DIR / "logo.svg"
    if logo_src.exists():
        copyfile(logo_src, ASSETS_OUT_DIR / "logo.svg")


def get_local_id(uri: str) -> str:
    """Extract local ID from URI (last path segment)."""
    u = uri.rstrip("/")
    return u.split("/")[-1]


def get_pref_label_de(concept) -> str | None:
    """Return the German prefLabel for a concept, or None."""
    for label in g.objects(concept, SKOS.prefLabel):
        if isinstance(label, Literal) and label.language == "de":
            return str(label)
    for label in g.objects(concept, SKOS.prefLabel):
        if isinstance(label, Literal):
            return str(label)
    return None


def lang_sorted_literals(lits):
    """Return list of (lang, text) sorted by lang then text."""
    out = []
    for l in lits:
        if isinstance(l, Literal):
            out.append((l.language or "", str(l)))
    return sorted(out, key=lambda x: (x[0], x[1].lower()))


def render_badge(notation_text: str) -> str:
    """Render an entityType badge if notation_text is non-empty."""
    if not notation_text:
        return ""
    first_type = notation_text.split(",")[0].strip()
    return f'<span class="badge badge-{escape(first_type)}">{escape(notation_text)}</span>'


# ---------------------------------------------------------------------------
# Detail page builder
# ---------------------------------------------------------------------------

def write_detail_page(concept):
    uri = str(concept)
    cid = get_local_id(uri)

    pref      = list(g.objects(concept, SKOS.prefLabel))
    alts      = list(g.objects(concept, SKOS.altLabel))
    notes     = list(g.objects(concept, SKOS.note))
    notations = list(g.objects(concept, SKOS.notation))
    exact     = list(g.objects(concept, SKOS.exactMatch))
    close     = list(g.objects(concept, SKOS.closeMatch))
    related   = list(g.objects(concept, SKOS.related))

    pref_de = None
    for p in pref:
        if isinstance(p, Literal) and p.language == "de":
            pref_de = str(p)
            break
    if not pref_de and pref:
        pref_de = str(pref[0])

    display_title = pref_de or cid
    initial = display_title[0].upper() if display_title and display_title[0].isalpha() else "#"

    out_dir = ID_DIR / cid
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "index.html"

    notation_text = ", ".join(sorted({str(n) for n in notations})) if notations else ""
    badge_html = render_badge(notation_text)

    toc_entries = []

    def render_section(sec_id, title, body_html):
        toc_entries.append((sec_id, title))
        return f"""<section class="detail-section" id="{escape(sec_id)}">
  <h2>{escape(title)}</h2>
  <table class="dl-table">{body_html}</table>
</section>"""

    def render_lit_list(sec_id, title, lits):
        items = lang_sorted_literals(lits)
        if not items:
            return ""
        rows = []
        for lang, text in items:
            lang_disp = escape(lang) if lang else "\u2013"
            rows.append(f"<tr><td class='lang'>{lang_disp}</td><td>{escape(text)}</td></tr>")
        return render_section(sec_id, title, "".join(rows))

    def render_uri_list(sec_id, title, uris):
        if not uris:
            return ""
        rows = []
        for u in sorted({str(x) for x in uris}):
            eu = escape(u)
            rows.append(
                f"<tr><td colspan='2'><a class='ext-link' href='{eu}' target='_blank' rel='noopener'>{eu}</a></td></tr>"
            )
        return render_section(sec_id, title, "".join(rows))

    def render_related_list(sec_id, title, related_uris):
        if not related_uris:
            return ""
        rows = []
        for rel in sorted(related_uris, key=lambda r: str(r)):
            rel_id    = get_local_id(str(rel))
            rel_label = get_pref_label_de(rel) or rel_id
            rel_href  = f"../{quote(rel_id)}/"
            rel_not   = next(g.objects(rel, SKOS.notation), None)
            rel_type  = str(rel_not) if rel_not else ""
            rel_badge = render_badge(rel_type)
            rows.append(
                f"<tr><td colspan='2'>"
                f"<a class='rel-link' href='{escape(rel_href)}'>{escape(rel_label)}</a>{rel_badge}"
                f" <span class='id-mono'>{escape(rel_id)}</span>"
                f"</td></tr>"
            )
        return render_section(sec_id, title, "".join(rows))

    sections_html = "\n".join(filter(None, [
        render_lit_list("prefLabel", "Bevorzugte Benennung (prefLabel)", pref),
        render_lit_list("altLabel", "Alternative Benennungen (altLabel)", alts),
        render_lit_list("note", "Anmerkung (note)", notes),
        render_uri_list("exactMatch", "exactMatch", exact),
        render_uri_list("closeMatch", "closeMatch", close),
        render_related_list("related", "Verwandte Konzepte (related)", related),
    ]))

    toc_html = ""
    if toc_entries:
        toc_items = "".join(
            f'<li><a href="#{escape(sec_id)}">{escape(title)}</a></li>'
            for sec_id, title in toc_entries
        )
        toc_html = f"""<div class="sidebar-block">
    <div class="sidebar-title">Auf dieser Seite</div>
    <ul class="sidebar-toc">{toc_items}</ul>
  </div>"""

    type_meta_html = (
        f'<div class="sidebar-meta-row"><span class="sidebar-meta-label">Typ</span>{badge_html}</div>'
        if badge_html else ""
    )

    page = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(display_title)} \u2013 FPV</title>
<link rel="stylesheet" href="../../assets/style.css">
</head>
<body>
{render_chrome_top("../../", is_index=False)}
<div class="web-layout">
  <aside class="web-sidebar" aria-label="Konzept-Navigation">
    <div class="sidebar-block">
      <a class="sidebar-back" href="../../index.html">\u2190 Zur \u00dcbersicht</a>
    </div>
    <div class="sidebar-block">
      <div class="sidebar-title">Konzept-Metadaten</div>
      <div class="sidebar-meta">
        <div class="sidebar-meta-row">
          <span class="sidebar-meta-label">ID</span>
          <code>{escape(cid)}</code>
        </div>
        {type_meta_html}
        <div class="sidebar-meta-row">
          <span class="sidebar-meta-label">URI</span>
          <div class="sidebar-uri" id="concept-uri-text">{escape(uri)}</div>
          <button type="button" class="copy-uri-btn" onclick="copyUri(this)">URI kopieren</button>
        </div>
      </div>
    </div>
    {toc_html}
  </aside>
  <main class="web-main">
    <nav class="breadcrumb" aria-label="Brotkr\u00fcmelnavigation">
      <a href="../../index.html">\u00dcbersicht</a>
      <span class="breadcrumb-sep" aria-hidden="true">/</span>
      <a href="../../index.html#{escape(quote(initial))}">{escape(initial)}</a>
      <span class="breadcrumb-sep" aria-hidden="true">/</span>
      <span>{escape(display_title)}</span>
    </nav>
    <h1 id="top">{escape(display_title)}{badge_html}</h1>
    <div class="detail-uri">{escape(uri)}</div>
    {sections_html}
    <div class="web-nach-oben"><a href="#top">\u2191 Nach oben</a></div>
  </main>
</div>
{FOOTER_HTML}
<script>
function copyUri(btn) {{
  const text = document.getElementById("concept-uri-text").textContent;
  if (!navigator.clipboard) return;
  navigator.clipboard.writeText(text).then(() => {{
    const orig = btn.textContent;
    btn.textContent = "Kopiert \u2713";
    setTimeout(() => {{ btn.textContent = orig; }}, 1500);
  }});
}}
</script>
</body>
</html>
"""
    out_file.write_text(page, encoding="utf-8")


# ---------------------------------------------------------------------------
# Build assets & concept list for index
# ---------------------------------------------------------------------------

write_assets()

concept_rows = []
type_counts = Counter()

for concept in sorted(set(g.subjects(RDF.type, SKOS.Concept)), key=lambda s: str(s)):
    uri = str(concept)
    cid = get_local_id(uri)

    pref_de = get_pref_label_de(concept)
    if not pref_de:
        continue

    notation = next(g.objects(concept, SKOS.notation), None)
    etype = str(notation) if notation else ""
    if etype:
        type_counts[etype] += 1

    write_detail_page(concept)

    concept_rows.append({
        "id":      cid,
        "uri":     uri,
        "pref":    pref_de,
        "type":    etype,
        "initial": pref_de[0].upper() if pref_de and pref_de[0].isalpha() else "#",
    })

concept_rows.sort(key=lambda x: (x["initial"] == "#", x["pref"].lower()))
alphabet = sorted(
    {c["initial"] for c in concept_rows},
    key=lambda ch: (ch == "#", ch),
)
total_concepts = len(concept_rows)


# ---------------------------------------------------------------------------
# Build index.html
# ---------------------------------------------------------------------------

def link_to_detail(cid: str) -> str:
    return f"id/{quote(cid)}/"


sidebar_type_buttons = [
    f"""<button type="button" data-type="all" onclick="setType('all')">
        <span class="type-nav-left"><span class="type-dot"></span><span class="type-nav-name">Alle Konzepte</span></span>
        <span class="type-nav-count">{total_concepts}</span>
      </button>"""
]
overview_cards = []

for code, label in ENTITY_TYPES:
    cnt = type_counts.get(code, 0)
    sidebar_type_buttons.append(
        f"""<button type="button" data-type="{escape(code)}" onclick="setType('{escape(code)}')">
        <span class="type-nav-left"><span class="type-dot type-dot-{escape(code)}"></span><span class="type-nav-name">{escape(label)}</span></span>
        <span class="type-nav-count">{cnt}</span>
      </button>"""
    )
    cnt_word = "Konzept" if cnt == 1 else "Konzepte"
    overview_cards.append(
        f"""<button type="button" class="type-card" data-type="{escape(code)}" onclick="setType('{escape(code)}')">
        <span class="type-card-top">
          <span class="type-card-title">{escape(label)}</span>
          <span class="badge badge-{escape(code)}">{escape(code)}</span>
        </span>
        <span class="type-card-count">{cnt} {cnt_word}</span>
      </button>"""
    )

sidebar_az_buttons = "".join(
    f'<button type="button" data-letter="{escape(letter)}" onclick="selectLetter(\'{escape(letter)}\')">{escape(letter)}</button>'
    for letter in alphabet
)

overview_az_buttons = "".join(
    f'<button type="button" data-letter="{escape(letter)}" onclick="selectLetter(\'{escape(letter)}\')">{escape(letter)}</button>'
    for letter in alphabet
)

index_parts = [f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fraktionsprotokolle Vokabular (FPV)</title>
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
{render_chrome_top("", is_index=True)}
<div class="web-layout">
  <aside class="web-sidebar" aria-label="Suche und Navigation">
    <div class="sidebar-block">
      <div class="sidebar-title">Suche</div>
      <div class="search-wrap">
        <svg class="search-icon" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
          <circle cx="9" cy="9" r="6"></circle>
          <path d="M13.5 13.5L18 18" stroke-linecap="round"></path>
        </svg>
        <input id="q" type="search" placeholder="Begriff oder ID suchen\u2009\u2026" aria-label="Vokabular durchsuchen" oninput="applyFilters()">
        <button id="search-clear" type="button" class="search-clear" aria-label="Suche leeren" onclick="clearSearch()">\u00d7</button>
      </div>
      <div id="search-scope" class="search-scope" aria-live="polite">
        <span id="search-scope-text" class="search-scope-text"></span>
        <button type="button" onclick="clearScope()">Alle</button>
      </div>
      <label class="toggle-row" for="toggle-all">
        <span class="toggle-label">Alle Konzepte anzeigen</span>
        <span class="toggle-switch">
          <input id="toggle-all" type="checkbox" onchange="toggleShowAll(this.checked)">
          <span class="toggle-slider" aria-hidden="true"></span>
        </span>
      </label>
    </div>
    <div class="sidebar-block">
      <div class="sidebar-title">Kategorien</div>
      <div class="type-nav" role="group" aria-label="Filter nach Kategorie">
        {"".join(sidebar_type_buttons)}
      </div>
    </div>
    <div class="sidebar-block">
      <div class="sidebar-title">A\u2013Z</div>
      <div class="az-nav" aria-label="Alphabetische Auswahl">{sidebar_az_buttons}</div>
    </div>
  </aside>
  <main class="web-main">
    <h1 id="top">Fraktionsprotokolle Vokabular (FPV)</h1>
    <div class="web-hinweis">
      Diese Webseite dient der \u00fcbersichtlichen Darstellung des kontrollierten (Schlagwort-)Vokabulars
      (<a href="https://github.com/Fraktionsprotokolle-de/fpv-skos/" target="_blank" rel="noopener">Fraktionsprotokolle Vocabulary, FPV</a>)
      der wissenschaftlichen Edition
      <a href="https://fraktionsprotokolle.de/" target="_blank" rel="noopener">\u00bbFraktionen im Deutschen Bundestag 1949\u20132005\u00ab</a>.
      Sie wird automatisch aus der aktuellen Arbeitsfassung von
      <a href="https://github.com/Fraktionsprotokolle-de/fpv-skos/blob/main/src/fpv.ttl" target="_blank" rel="noopener">fpv.ttl</a>
      erzeugt und spiegelt den laufenden Bearbeitungsstand wider; der in der Online-Edition unter
      <a href="https://fraktionsprotokolle.de/" target="_blank" rel="noopener">fraktionsprotokolle.de</a>
      eingesetzte Datenstand kann daher zeitweise abweichen.
    </div>

    <div id="start-overview">
      <section class="overview-section" aria-label="Kategorien im \u00dcberblick">
        <h2 class="overview-heading">Nach Kategorie st\u00f6bern</h2>
        <div class="type-cards">
          {"".join(overview_cards)}
        </div>
      </section>
      <section class="overview-section" aria-label="Alphabetischer Einstieg">
        <h2 class="overview-heading">Nach Anfangsbuchstaben st\u00f6bern</h2>
        <div class="overview-az">{overview_az_buttons}</div>
      </section>
      <div class="overview-actions">
        <span class="overview-hint">Aktuell umfasst das Vokabular <strong>{total_concepts} Konzepte</strong>. W\u00e4hlen Sie eine Kategorie, einen Buchstaben oder nutzen Sie die Suche.</span>
        <button type="button" class="btn-primary-soft" onclick="toggleShowAll(true)">Alle {total_concepts} Konzepte anzeigen</button>
      </div>
    </div>

    <div id="results-toolbar" class="results-toolbar" aria-live="polite">
      <div class="results-status">
        <span id="result-count" class="results-count">{total_concepts} Konzepte</span>
        <span id="active-chips"></span>
      </div>
      <button type="button" class="btn-ghost" onclick="resetView()">Zur Startansicht</button>
    </div>

    <div id="empty-state" class="empty-state">Keine passenden Konzepte gefunden.</div>

    <div id="concept-list">
"""]

current_letter = None
for c in concept_rows:
    letter = c["initial"]
    if letter != current_letter:
        if current_letter is not None:
            index_parts.append("      </div>")  # close previous letter-group
        current_letter = letter
        index_parts.append(
            f'      <div class="letter-group" data-letter="{escape(letter)}">\n'
            f'        <h2 class="letter-heading" id="{escape(letter)}">{escape(letter)}</h2>'
        )

    cid = c["id"]
    href = link_to_detail(cid)
    search_blob = f"{c['pref']} {cid}".lower()
    badge_html = render_badge(c["type"])

    index_parts.append(
        f"""        <div class="concept" data-type="{escape(c['type'])}" data-search="{escape(search_blob)}" data-letter="{escape(letter)}">
          <div class="concept-main">
            <div class="concept-title-row"><a href="{escape(href)}">{escape(c['pref'])}</a>{badge_html}</div>
            <div class="concept-id">{escape(cid)}</div>
          </div>
          <span class="concept-uri">{escape(c['uri'])}</span>
        </div>"""
    )

if current_letter is not None:
    index_parts.append("      </div>")  # close last letter-group

index_parts.append(f"""    </div>
    <div id="back-to-top" class="web-nach-oben" style="display:none;"><a href="#top">\u2191 Nach oben</a></div>
  </main>
</div>
{FOOTER_HTML}
<script>
const totalConcepts = {total_concepts};
const typeLabels = {{
  org: "Organisationen & Institutionen",
  news: "Medien",
  pol: "Parteien & pol. Gruppen",
  com: "Unternehmen",
  law: "Gesetze & Rechtsnormen",
  topic: "Sachbegriffe"
}};

let activeType = "all";
let activeLetter = null;
let showAll = false;

function setActiveControls() {{
  document.querySelectorAll(".type-nav button").forEach(btn => {{
    btn.classList.toggle("active", btn.dataset.type === activeType);
  }});
  document.querySelectorAll(".az-nav button").forEach(btn => {{
    btn.classList.toggle("active", activeLetter !== null && btn.dataset.letter === activeLetter);
  }});
  const toggleEl = document.getElementById("toggle-all");
  if (toggleEl) toggleEl.checked = showAll;

  const input = document.getElementById("q");
  const scopeEl = document.getElementById("search-scope");
  const scopeText = document.getElementById("search-scope-text");
  if (activeType !== "all") {{
    const label = typeLabels[activeType] || activeType;
    if (input) input.placeholder = `In \u00bb${{label}}\u00ab suchen\u2009\u2026`;
    if (scopeText) scopeText.textContent = `Suche in: ${{label}}`;
    if (scopeEl) scopeEl.classList.add("visible");
  }} else {{
    if (input) input.placeholder = "Begriff oder ID suchen\u2009\u2026";
    if (scopeEl) scopeEl.classList.remove("visible");
  }}
}}

function renderChips(q) {{
  const container = document.getElementById("active-chips");
  if (!container) return;
  const parts = [];
  if (activeType !== "all") {{
    const label = typeLabels[activeType] || activeType;
    parts.push(`<span class="filter-chip">${{label}} <button type="button" aria-label="Kategorie entfernen" onclick="clearScope()">\u00d7</button></span>`);
  }}
  if (activeLetter !== null) {{
    parts.push(`<span class="filter-chip">Buchstabe ${{activeLetter}} <button type="button" aria-label="Buchstabe entfernen" onclick="clearLetter()">\u00d7</button></span>`);
  }}
  if (q) {{
    parts.push(`<span class="filter-chip">\u00bb${{q.replace(/</g, "&lt;")}}\u00ab <button type="button" aria-label="Suche leeren" onclick="clearSearch()">\u00d7</button></span>`);
  }}
  if (showAll && activeType === "all" && activeLetter === null && !q) {{
    parts.push(`<span class="filter-chip">Gesamtliste <button type="button" aria-label="Gesamtliste ausblenden" onclick="toggleShowAll(false)">\u00d7</button></span>`);
  }}
  container.innerHTML = parts.join(" ");
}}

function applyFilters() {{
  const input = document.getElementById("q");
  const rawQ = input ? input.value.trim() : "";
  const q = rawQ.toLowerCase();

  const clearBtn = document.getElementById("search-clear");
  if (clearBtn) clearBtn.classList.toggle("visible", rawQ.length > 0);

  const hasFilter = showAll || activeType !== "all" || activeLetter !== null || q.length > 0;

  const overviewEl = document.getElementById("start-overview");
  const listEl = document.getElementById("concept-list");
  const toolbarEl = document.getElementById("results-toolbar");
  const emptyEl = document.getElementById("empty-state");
  const topEl = document.getElementById("back-to-top");

  setActiveControls();

  // Compute available letters, per-category counts for current search, and total query matches
  const items = document.querySelectorAll(".concept");
  const lettersAvailable = {{}};
  const visibleByLetter = {{}};
  const countsByType = {{}};
  let shown = 0;
  let globalQueryMatches = 0;

  items.forEach(item => {{
    const queryOk = !q || item.dataset.search.includes(q);
    if (queryOk) {{
      globalQueryMatches += 1;
      const t = item.dataset.type;
      if (t) countsByType[t] = (countsByType[t] || 0) + 1;
    }}
    const typeOk = (activeType === "all") || (item.dataset.type === activeType);
    if (typeOk && queryOk) {{
      lettersAvailable[item.dataset.letter] = true;
    }}
    const letterOk = (activeLetter === null) || (item.dataset.letter === activeLetter);
    const show = hasFilter && typeOk && queryOk && letterOk;
    item.style.display = show ? "flex" : "none";
    if (show) {{
      shown += 1;
      visibleByLetter[item.dataset.letter] = true;
    }}
  }});

  document.querySelectorAll(".type-nav button").forEach(btn => {{
    const t = btn.dataset.type;
    const cnt = (t === "all") ? globalQueryMatches : (countsByType[t] || 0);
    const countSpan = btn.querySelector(".type-nav-count");
    if (countSpan) countSpan.textContent = cnt;
    btn.classList.toggle("type-empty", Boolean(q) && cnt === 0 && t !== activeType);
  }});

  document.querySelectorAll(".letter-group").forEach(grp => {{
    grp.style.display = visibleByLetter[grp.dataset.letter] ? "block" : "none";
  }});

  document.querySelectorAll(".az-nav button").forEach(btn => {{
    btn.classList.toggle("az-empty", !lettersAvailable[btn.dataset.letter]);
  }});

  if (!hasFilter) {{
    if (overviewEl) overviewEl.style.display = "block";
    if (listEl) listEl.classList.remove("visible");
    if (toolbarEl) toolbarEl.classList.remove("visible");
    if (emptyEl) emptyEl.style.display = "none";
    if (topEl) topEl.style.display = "none";
    return;
  }}

  if (overviewEl) overviewEl.style.display = "none";
  if (listEl) listEl.classList.toggle("visible", shown > 0);
  if (toolbarEl) toolbarEl.classList.add("visible");
  if (topEl) topEl.style.display = shown > 8 ? "block" : "none";

  if (emptyEl) {{
    if (shown === 0) {{
      const escQ = rawQ.replace(/</g, "&lt;");
      if (q && (activeType !== "all" || activeLetter !== null) && globalQueryMatches > 0) {{
        const scopeName = activeType !== "all" ? `\u00bb${{typeLabels[activeType] || activeType}}\u00ab` : `Buchstabe ${{activeLetter}}`;
        const hitWord = globalQueryMatches === 1 ? "Treffer" : "Treffer";
        emptyEl.innerHTML =
          `<div>Keine Treffer f\u00fcr <strong>\u00bb${{escQ}}\u00ab</strong> in ${{scopeName}} \u2014 im gesamten Vokabular gibt es <strong>${{globalQueryMatches}} ${{hitWord}}</strong>.</div>` +
          `<div class="empty-state-action"><button type="button" class="btn-primary-soft" onclick="searchInAll()">Im gesamten Vokabular suchen</button></div>`;
      }} else {{
        emptyEl.textContent = "Keine passenden Konzepte gefunden.";
      }}
      emptyEl.style.display = "block";
    }} else {{
      emptyEl.style.display = "none";
    }}
  }}

  const countEl = document.getElementById("result-count");
  if (countEl) {{
    const word = shown === 1 ? "Konzept" : "Konzepte";
    countEl.textContent = shown + " " + word + " (von " + totalConcepts + ")";
  }}
  renderChips(rawQ);
}}

function setType(type) {{
  activeType = type;
  activeLetter = null;
  if (type === "all") {{
    const hasQ = document.getElementById("q").value.trim().length > 0;
    showAll = !hasQ;
  }} else {{
    showAll = false;
  }}
  applyFilters();
}}

function clearScope() {{
  activeType = "all";
  applyFilters();
}}

function searchInAll() {{
  activeType = "all";
  activeLetter = null;
  applyFilters();
}}

function selectLetter(letter) {{
  if (showAll && activeType === "all" && !document.getElementById("q").value.trim()) {{
    const target = document.getElementById(letter);
    if (target) {{
      target.scrollIntoView({{ behavior: "smooth" }});
      return;
    }}
  }}
  showAll = false;
  activeLetter = (activeLetter === letter) ? null : letter;
  applyFilters();
  window.scrollTo({{ top: 0, behavior: "smooth" }});
}}

function clearLetter() {{
  activeLetter = null;
  applyFilters();
}}

function clearSearch() {{
  const input = document.getElementById("q");
  if (input) {{
    input.value = "";
    input.focus();
  }}
  applyFilters();
}}

function toggleShowAll(checked) {{
  showAll = Boolean(checked);
  if (showAll) {{
    activeType = "all";
    activeLetter = null;
    const input = document.getElementById("q");
    if (input) input.value = "";
  }}
  applyFilters();
}}

function resetView(ev) {{
  if (ev) ev.preventDefault();
  activeType = "all";
  activeLetter = null;
  showAll = false;
  const input = document.getElementById("q");
  if (input) input.value = "";
  if (window.location.hash) {{
    history.replaceState(null, "", window.location.pathname + window.location.search);
  }}
  applyFilters();
  window.scrollTo({{ top: 0, behavior: "smooth" }});
}}

window.addEventListener("DOMContentLoaded", () => {{
  const hash = decodeURIComponent((window.location.hash || "").replace(/^#/, ""));
  if (hash && document.querySelector(`.letter-group[data-letter="${{CSS.escape(hash)}}"]`)) {{
    activeLetter = hash;
  }}
  applyFilters();
}});
</script>
</body>
</html>
""")

(DOCS_DIR / "index.html").write_text("\n".join(index_parts), encoding="utf-8")

print(f"Build complete: {total_concepts} concepts -> docs/index.html, docs/id/<ID>/index.html, docs/assets/")
