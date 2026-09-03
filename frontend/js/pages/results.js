/**
 * Results — Renders opportunity results from demo data or API.
 * Supports loading states, error states, and dynamic rendering.
 */

import { api } from '../core/api.js';

// ── Status Mappings ──

const STATUS_MAP = {
    likely_match: { class: 'eligible', label: 'Likely match' },
    potential_match: { class: 'verification', label: 'Verify eligibility' },
    not_matched: { class: 'not-eligible', label: 'Not currently eligible' },
    insufficient_information: { class: 'future', label: 'Need more info' },
    eligible: { class: 'eligible', label: 'Likely match' },
    verification: { class: 'verification', label: 'Verify eligibility' },
    future: { class: 'future', label: 'Need more info' },
    'not-eligible': { class: 'not-eligible', label: 'Not currently eligible' },
};

const CATEGORY_LABELS = { exams: 'Exams', schemes: 'Schemes', business: 'Business' };

const DEADLINE_MAP = {
    open: { class: 'badge--open', label: 'Open' },
    upcoming: { class: 'badge--upcoming', label: 'Upcoming' },
    closing_soon: { class: 'badge--closing-soon', label: 'Closing soon' },
    closed: { class: 'badge--closed', label: 'Closed' },
    date_unknown: { class: 'badge--unknown', label: 'Dates TBA' },
};

// ── Loading / Error States ──

const LOADING_MESSAGES = [
    'Finding opportunities for you...',
    'Checking eligibility...',
    'Preparing your matches...',
];

let loadingInterval = null;

export function showLoading(container) {
    let msgIndex = 0;
    container.innerHTML = `
        <div class="results__loading">
            <div class="results__spinner" aria-hidden="true"></div>
            <p class="results__loading-text" id="loading-text">${LOADING_MESSAGES[0]}</p>
        </div>
    `;

    loadingInterval = setInterval(() => {
        msgIndex = (msgIndex + 1) % LOADING_MESSAGES.length;
        const el = document.getElementById('loading-text');
        if (el) el.textContent = LOADING_MESSAGES[msgIndex];
    }, 2000);
}

export function hideLoading() {
    if (loadingInterval) {
        clearInterval(loadingInterval);
        loadingInterval = null;
    }
}

export function showError(container, message, onRetry) {
    hideLoading();
    container.innerHTML = `
        <div class="results__error">
            <div class="results__error-icon" aria-hidden="true">⚠</div>
            <h2 class="results__error-title">Something went wrong</h2>
            <p class="results__error-message">${message}</p>
            <div class="results__error-actions">
                <button class="btn btn--primary" id="error-retry">Try Again</button>
                <button class="btn btn--secondary" id="error-back">Back to Profile</button>
            </div>
        </div>
    `;
    if (onRetry) {
        document.getElementById('error-retry')?.addEventListener('click', onRetry);
    }
    document.getElementById('error-back')?.addEventListener('click', () => {
        window.location.reload();
    });
}

// ── Explanation Rendering ──

function renderExplanation(eligibility) {
    if (!eligibility) return '';

    const items = [];

    // Passed requirements
    if (eligibility.reasons && eligibility.reasons.length > 0) {
        eligibility.reasons.forEach(r => {
            items.push({
                text: r.message || `${r.field.replace(/_/g, ' ')}: requirement met`,
                icon: 'yes',
            });
        });
    }

    // Unknown requirements (need more info)
    if (eligibility.unknown_requirements && eligibility.unknown_requirements.length > 0) {
        eligibility.unknown_requirements.forEach(r => {
            items.push({
                text: r.message || `${r.field.replace(/_/g, ' ')}: needs information`,
                icon: 'maybe',
            });
        });
    }

    // Failed requirements
    if (eligibility.failed_requirements && eligibility.failed_requirements.length > 0) {
        eligibility.failed_requirements.forEach(r => {
            items.push({
                text: r.message || `${r.field.replace(/_/g, ' ')}: not met`,
                icon: 'no',
            });
        });
    }

    // Fallback to explanation text
    if (items.length === 0 && eligibility.explanation) {
        items.push({ text: eligibility.explanation, icon: 'maybe' });
    }

    if (items.length === 0) {
        items.push({ text: 'Verify eligibility with official sources.', icon: 'maybe' });
    }

    const isPotential = eligibility.status === 'potential_match' || eligibility.status === 'insufficient_information';
    const title = isPotential ? 'Why this may match' : 'Why this matches';

    return `
        <div class="result-card__explanation">
            <p class="result-card__explanation-title">${title}</p>
            ${items.map(exp => `
                <div class="result-card__match">
                    <span class="result-card__match-icon result-card__match-icon--${exp.icon}">
                        ${exp.icon === 'yes' ? '✓' : exp.icon === 'no' ? '✕' : '?'}
                    </span>
                    <span>${exp.text}</span>
                </div>
            `).join('')}
        </div>
    `;
}

// ── Deadline Badge ──

function renderDeadlineBadge(deadline) {
    if (!deadline) return '';
    const cls = DEADLINE_MAP[deadline.status] || DEADLINE_MAP.date_unknown;
    return `<span class="badge badge--sm ${cls.class}">${cls.label}</span>`;
}

// ── Verification Badge ──

function renderVerification(opp) {
    if (opp.is_demo) {
        return '<span class="badge badge--demo badge--sm">Demo data</span>';
    }
    if (opp.verification_status === 'verified') {
        const dateStr = opp.last_verified_date ? ` · Verified ${opp.last_verified_date}` : '';
        return `<span class="badge badge--verified badge--sm">Verified${dateStr}</span>`;
    }
    return '<span class="badge badge--unverified badge--sm">Unverified</span>';
}

// ── Card Rendering ──

function renderResultCard(result) {
    const opp = result.opportunity || result;
    const eligibility = result.eligibility || null;
    const relevance = result.relevance || null;
    const deadline = result.deadline || null;

    const category = opp.category?.slug || opp.category || 'exams';
    const categoryName = opp.category?.name || CATEGORY_LABELS[category] || category;
    const title = opp.name || opp.title || 'Untitled Opportunity';
    const desc = opp.description || '';
    const org = opp.source_organization || opp.org || '';
    const isDemo = opp.is_demo;
    const slug = opp.slug || '';

    let status;
    if (eligibility) {
        status = STATUS_MAP[eligibility.status] || STATUS_MAP.potential_match;
    } else {
        status = STATUS_MAP.verification;
    }

    const demoBadge = isDemo ? '<span class="badge badge--demo badge--sm">Demo</span>' : '';
    const deadlineBadge = renderDeadlineBadge(deadline);
    const verificationBadge = renderVerification(opp);
    const explanationHTML = renderExplanation(eligibility);

    // Date text for footer
    let dateText = '';
    if (deadline && deadline.detail) {
        dateText = deadline.detail;
    } else if (opp.application_closing_date) {
        dateText = `Closes ${opp.application_closing_date}`;
    }

    return `
        <article class="result-card" data-category="${category}" data-slug="${slug}" data-opp-id="${opp.id || ''}">
            <div class="result-card__accent result-card__accent--${category}"></div>
            <div class="result-card__body">
                <div class="result-card__header">
                    <span class="badge badge--${category} badge--sm">${categoryName}</span>
                    ${demoBadge}
                    ${deadlineBadge}
                    <span class="eligibility-inline eligibility-inline--${status.class}">
                        <span class="eligibility-inline__dot"></span> ${status.label}
                    </span>
                </div>
                <h3 class="result-card__title">${title}</h3>
                <p class="result-card__desc">${desc}</p>

                ${explanationHTML}
            </div>
            <div class="result-card__footer">
                <span class="result-card__org">${org}${dateText ? ' · ' + dateText : ''}</span>
                <div class="result-card__actions">
                    <button class="result-card__save save-btn" data-opp-id="${opp.id || ''}" data-opp-name="${title}" aria-label="Save ${title}">Save</button>
                    <a href="/opportunities/${slug}" class="btn btn--ghost btn--sm" data-detail-link>View details →</a>
                </div>
            </div>
        </article>
    `;
}

// ── Follow-Up Suggestions ──

function renderFollowUps(followUps) {
    if (!followUps || !followUps.suggestions || followUps.suggestions.length === 0) {
        return '';
    }

    return `
        <div class="results__follow-ups">
            <p class="results__follow-ups-title">Discover more opportunities</p>
            <p class="results__follow-ups-message">${followUps.message}</p>
            <div class="results__follow-ups-list">
                ${followUps.suggestions.map(s => `
                    <div class="results__follow-up-item">
                        <span class="results__follow-up-label">${s.label}</span>
                        <span class="results__follow-up-impact">${s.opportunity_count} opportunit${s.opportunity_count === 1 ? 'y' : 'ies'}</span>
                    </div>
                `).join('')}
            </div>
            <a href="/find-opportunities" class="btn btn--secondary btn--sm">Complete Profile →</a>
        </div>
    `;
}

// ── Profile Completeness ──

function renderProfileCompleteness(completeness) {
    if (!completeness) return '';

    const pct = completeness.percentage || 0;
    const missing = completeness.missing_fields || [];

    if (missing.length === 0) return '';

    return `
        <div class="results__completeness">
            <div class="results__completeness-bar">
                <div class="results__completeness-fill" style="width: ${pct}%"></div>
            </div>
            <p class="results__completeness-text">Profile ${Math.round(pct)}% complete</p>
        </div>
    `;
}

// ── Filter Tabs ──

function setupFilters(list) {
    const tabs = document.querySelectorAll('.results__tab');
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => { t.classList.remove('results__tab--active'); t.setAttribute('aria-selected', 'false'); });
            tab.classList.add('results__tab--active');
            tab.setAttribute('aria-selected', 'true');

            const filter = tab.dataset.filter;
            const cards = list.querySelectorAll('.result-card');
            cards.forEach(card => {
                if (filter === 'all' || card.dataset.category === filter) {
                    card.style.display = 'block';
                } else {
                    card.style.display = 'none';
                }
            });
        });
    });
}

// ── Save Buttons ──

function initSaveButtons(container) {
    const saveBtns = container.querySelectorAll('.save-btn[data-opp-id]');
    if (!saveBtns.length) return;

    // Check saved state for all buttons
    saveBtns.forEach(async (btn) => {
        const oppId = btn.dataset.oppId;
        if (!oppId) return;

        try {
            const result = await api.checkSaved(oppId);
            if (result && result.saved) {
                btn.textContent = 'Saved';
                btn.classList.add('saved');
                btn.setAttribute('aria-label', `Remove ${btn.dataset.oppName || 'opportunity'} from saved`);
            }
        } catch {
            // Not logged in or error — leave as "Save"
        }
    });

    // Attach click handlers
    container.addEventListener('click', async (e) => {
        const btn = e.target.closest('.save-btn[data-opp-id]');
        if (!btn) return;

        e.preventDefault();
        e.stopPropagation();

        const oppId = btn.dataset.oppId;
        const oppName = btn.dataset.oppName || 'opportunity';
        const isSaved = btn.classList.contains('saved');

        btn.disabled = true;

        try {
            if (isSaved) {
                const result = await api.unsaveOpportunity(oppId);
                if (result && result.error === 'unauthorized') {
                    showToast('Please sign in to manage saved opportunities.', 'info');
                    setTimeout(() => { window.location.href = '/login'; }, 1500);
                    return;
                }
                btn.textContent = 'Save';
                btn.classList.remove('saved');
                btn.setAttribute('aria-label', `Save ${oppName}`);
                showToast('Removed from saved opportunities');
            } else {
                const result = await api.saveOpportunity(oppId);
                if (result && result.error === 'unauthorized') {
                    // Store save intent for post-login redirect
                    try { sessionStorage.setItem('pendingSave', window.location.pathname + window.location.search); } catch {}
                    showToast('Create an account to save opportunities.', 'info');
                    setTimeout(() => { window.location.href = '/register'; }, 1500);
                    return;
                }
                btn.textContent = 'Saved';
                btn.classList.add('saved');
                btn.setAttribute('aria-label', `Remove ${oppName} from saved`);
                showToast('Opportunity saved!');
            }
        } catch (err) {
            showToast(err.message || 'Failed to save', 'error');
        } finally {
            btn.disabled = false;
        }
    });
}

function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `toast toast--${type}`;
    toast.textContent = message;
    toast.style.cssText = 'position:fixed;bottom:2rem;right:2rem;padding:0.75rem 1.25rem;border-radius:8px;font-size:0.9rem;font-weight:500;z-index:1000;animation:slideUp 0.3s ease;box-shadow:0 4px 12px rgba(0,0,0,0.15);';
    if (type === 'error') { toast.style.background = '#dc2626'; toast.style.color = '#fff'; }
    else if (type === 'info') { toast.style.background = '#1e40af'; toast.style.color = '#fff'; }
    else { toast.style.background = '#166534'; toast.style.color = '#fff'; }
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
}

// ── Entrance Animation ──

function animateEntrance(list) {
    const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (prefersReducedMotion) return;

    const cards = list.querySelectorAll('.result-card');
    cards.forEach((card, i) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(16px)';
        card.style.transition = `opacity 350ms ${i * 60}ms ease, transform 350ms ${i * 60}ms ease`;
        requestAnimationFrame(() => {
            requestAnimationFrame(() => {
                card.style.opacity = '1';
                card.style.transform = 'translateY(0)';
            });
        });
    });
}

// ── Update Stats ──

function updateStats(response) {
    const counts = response.counts || {};
    const results = response.results || [];

    const exams = results.filter(r => (r.opportunity?.category?.slug || r.category) === 'exams');
    const schemes = results.filter(r => (r.opportunity?.category?.slug || r.category) === 'schemes');
    const business = results.filter(r => (r.opportunity?.category?.slug || r.category) === 'business');

    const set = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
    set('stat-exams', exams.length);
    set('stat-schemes', schemes.length);
    set('stat-business', business.length);
    set('stat-likely', counts.likely_match || 0);
    set('stat-potential', counts.potential_match || 0);
    set('stat-needs-info', counts.insufficient_information || 0);
    set('tab-count-exams', exams.length);
    set('tab-count-schemes', schemes.length);
    set('tab-count-business', business.length);
}

// ── Main Render Function ──

/**
 * Render results from profile.
 * @param {object} profile - User profile from onboarding
 * @returns {Promise<void>}
 */
export async function renderResults(profile) {
    const list = document.getElementById('results-list');
    const loadingContainer = document.getElementById('results-loading');
    const followUpsContainer = document.getElementById('results-follow-ups');
    const completenessContainer = document.getElementById('results-completeness');

    // Show loading
    if (loadingContainer) {
        loadingContainer.style.display = 'block';
        showLoading(loadingContainer);
    }
    if (list) list.innerHTML = '';

    try {
        const response = await api.getMatches(profile);
        const results = response.results || [];

        // Hide loading
        if (loadingContainer) {
            loadingContainer.style.display = 'none';
            hideLoading();
        }

        // Update stats
        updateStats(response);

        // Render profile completeness
        if (completenessContainer) {
            completenessContainer.innerHTML = renderProfileCompleteness(response.profile_completeness);
        }

        // Render follow-up suggestions
        if (followUpsContainer) {
            followUpsContainer.innerHTML = renderFollowUps(response.follow_ups);
        }

        // Show demo badge only in demo mode (hidden by default in HTML)
        const demoBadge = document.getElementById('demo-badge');
        if (demoBadge && api.getMode && api.getMode() === 'demo') {
            demoBadge.style.display = '';
        }

        // Render cards
        if (list) {
            list.innerHTML = results.map(r => renderResultCard(r)).join('');
            setupFilters(list);
            initSaveButtons(list);
            animateEntrance(list);
        }
    } catch (err) {
        console.error('Failed to load matches:', err);
        if (loadingContainer) {
            hideLoading();
            showError(
                loadingContainer,
                err.message || 'We couldn\'t find your opportunities right now.',
                () => renderResults(profile)
            );
        }
    }
}
