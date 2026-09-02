# SEO Specification

## Overview

SEO is a major product component. Each opportunity type creates indexable pages that drive organic traffic.

## Page Structure

### Homepage
- Title: "स्वतंत्र AVSAR | Discover India's Opportunities"
- Description: "Discover competitive exams, government schemes, and business opportunities tailored to your profile. Find what you're eligible for."
- URL: `/`

### Category Pages
- Exams: `/exams`
- Schemes: `/schemes`
- Business: `/business`

### Detail Pages (SEO-optimized slugs)
- Exams: `/exams/{slug}` (e.g., `/exams/upsc-civil-services-examination`)
- Schemes: `/schemes/{slug}`
- Business: `/business/{slug}`

### Search Results
- `/search?q=...`

## Meta Tags

### Every Page
```html
<title>{Page Title} | स्वतंत्र AVSAR</title>
<meta name="description" content="{Unique description, max 160 chars}">
<link rel="canonical" href="{Full canonical URL}">

<!-- Open Graph -->
<meta property="og:title" content="{Title}">
<meta property="og:description" content="{Description}">
<meta property="og:type" content="website">
<meta property="og:url" content="{URL}">
<meta property="og:site_name" content="स्वतंत्र AVSAR">
<meta property="og:image" content="{Social share image}">

<!-- Twitter -->
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{Title}">
<meta name="twitter:description" content="{Description}">
```

### Opportunity Detail Pages
```html
<meta name="robots" content="index, follow">
<meta name="last-modified" content="{Last updated date}">
```

## Semantic HTML

```html
<header>    <!-- Site header, navigation -->
<nav>       <!-- Navigation -->
<main>      <!-- Main content -->
<article>   <!-- Opportunity content -->
<section>   <!-- Content sections -->
<aside>     <!-- Related content -->
<footer>    <!-- Site footer -->
<h1>        <!-- One per page -->
<h2>        <!-- Section headings -->
<h3>        <!-- Sub-section headings -->
<time>      <!-- Dates -->
<dl>         <!-- Definition lists for key-value pairs -->
```

## Structured Data (JSON-LD)

### Opportunity (Exam)
```json
{
  "@context": "https://schema.org",
  "@type": "EducationalOccupationalProgram",
  "name": "UPSC Civil Services Examination",
  "description": "...",
  "provider": {
    "@type": "Organization",
    "name": "Union Public Service Commission"
  },
  "url": "https://yourdomain.com/exams/upsc-civil-services-examination",
  "datePosted": "2026-01-01",
  "validThrough": "2026-03-31",
  "educationalLevel": "Graduate",
  "occupationalCategory": "Government"
}
```

### Scheme
```json
{
  "@context": "https://schema.org",
  "@type": "GovernmentProgram",
  "name": "PM-KISAN",
  "description": "...",
  "provider": {
    "@type": "GovernmentOrganization",
    "name": "Ministry of Agriculture"
  },
  "url": "https://yourdomain.com/schemes/pm-kisan"
}
```

### Website
```json
{
  "@context": "https://schema.org",
  "@type": "WebSite",
  "name": "स्वतंत्र AVSAR",
  "url": "https://yourdomain.com",
  "potentialAction": {
    "@type": "SearchAction",
    "target": "https://yourdomain.com/search?q={search_term_string}",
    "query-input": "required name=search_term_string"
  }
}
```

### BreadcrumbList
```json
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    { "@type": "ListItem", "position": 1, "name": "Home", "item": "/" },
    { "@type": "ListItem", "position": 2, "name": "Exams", "item": "/exams" },
    { "@type": "ListItem", "position": 3, "name": "UPSC CSE" }
  ]
}
```

## URL Structure

- Clean, descriptive slugs
- Lowercase, hyphenated
- No dates in URLs (for evergreen content)
- No query parameters for content pages

## Content Quality

### Requirements for Indexable Pages
- Minimum 300 words of unique, useful content
- Official source links
- Last verified date
- Eligibility information
- Actionable next steps

### Avoid
- Thin pages with minimal content
- Duplicate content across pages
- Keyword stuffing
- Hidden text

## Internal Linking

### Strategy
- Homepage links to category pages
- Category pages link to top opportunities
- Opportunity pages link to related opportunities
- All pages link to homepage
- Breadcrumb navigation on all pages

### Anchor Text
- Descriptive, not generic
- Include relevant keywords naturally
- Example: "UPSC Civil Services Examination" not "click here"

## Sitemap

### XML Sitemap
```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://yourdomain.com/</loc>
    <lastmod>2026-01-01</lastmod>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>
  <url>
    <loc>https://yourdomain.com/exams</loc>
    <lastmod>2026-01-01</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.9</priority>
  </url>
  <!-- Each opportunity page -->
</urlset>
```

- Generate dynamically from database
- Include lastmod from opportunity updated_at
- Submit to Google Search Console

## Page Speed

### Frontend
- Minified CSS/JS (or clean, small files)
- Lazy load images
- Minimal third-party scripts
- Preload critical CSS
- Responsive images

### Backend
- Database indexes on slug columns
- API pagination
- Efficient queries (no N+1)

## Mobile SEO

- Mobile-first responsive design
- Fast loading on mobile
- Touch-friendly UI
- No horizontal scrolling
- Viewport meta tag

## Open Graph Images

For MVP: Use a default social share image per category.
Later: Generate dynamic OG images with opportunity titles.

## Monitoring

- Google Search Console
- Bing Webmaster Tools
- Monitor crawl errors
- Track indexed pages
- Monitor search rankings
