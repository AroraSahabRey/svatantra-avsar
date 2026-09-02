/**
 * User account pages — auth, dashboard, profile, saved opportunities.
 */

const API_BASE = '/api';

const INDIAN_STATES = [
    'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chhattisgarh',
    'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh', 'Jharkhand',
    'Karnataka', 'Kerala', 'Madhya Pradesh', 'Maharashtra', 'Manipur',
    'Meghalaya', 'Mizoram', 'Nagaland', 'Odisha', 'Punjab',
    'Rajasthan', 'Sikkim', 'Tamil Nadu', 'Telangana', 'Tripura',
    'Uttar Pradesh', 'Uttarakhand', 'West Bengal',
    'Andaman and Nicobar Islands', 'Chandigarh',
    'Dadra and Nagar Haveli and Daman and Diu', 'Delhi',
    'Jammu and Kashmir', 'Ladakh', 'Lakshadweep', 'Puducherry',
];

// ── API helpers ──

async function apiCall(path, options = {}) {
    const url = `${API_BASE}${path}`;
    const config = {
        headers: { 'Content-Type': 'application/json' },
        ...options,
    };

    const response = await fetch(url, config);

    if (response.status === 204) return null;

    const data = await response.json();

    if (!response.ok) {
        const msg = data?.detail || 'Something went wrong';
        throw new Error(msg);
    }

    return data;
}

// ── Registration ──

const registerForm = document.getElementById('register-form');
if (registerForm) {
    registerForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const errorEl = document.getElementById('error-msg');
        const btn = registerForm.querySelector('button[type="submit"]');

        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;
        const confirmPassword = document.getElementById('confirm-password').value;
        const displayName = document.getElementById('display-name')?.value || null;

        errorEl.classList.remove('visible');

        // Client-side validation
        if (password.length < 8) {
            errorEl.textContent = 'Password must be at least 8 characters';
            errorEl.classList.add('visible');
            return;
        }
        if (!/[A-Z]/.test(password)) {
            errorEl.textContent = 'Password must contain at least one uppercase letter';
            errorEl.classList.add('visible');
            return;
        }
        if (!/[0-9]/.test(password)) {
            errorEl.textContent = 'Password must contain at least one digit';
            errorEl.classList.add('visible');
            return;
        }
        if (password !== confirmPassword) {
            errorEl.textContent = 'Passwords do not match';
            errorEl.classList.add('visible');
            return;
        }

        btn.disabled = true;
        btn.textContent = 'Creating account...';

        try {
            await apiCall('/auth/register', {
                method: 'POST',
                body: JSON.stringify({
                    email,
                    password,
                    confirm_password: confirmPassword,
                    display_name: displayName,
                }),
            });
            // Redirect to saved intent or dashboard
            const pending = sessionStorage.getItem('pendingSave');
            if (pending) { sessionStorage.removeItem('pendingSave'); window.location.href = pending; }
            else { window.location.href = '/dashboard'; }
        } catch (err) {
            errorEl.textContent = err.message;
            errorEl.classList.add('visible');
        } finally {
            btn.disabled = false;
            btn.textContent = 'Create Account';
        }
    });
}

// ── Login ──

const loginForm = document.getElementById('login-form');
if (loginForm) {
    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const errorEl = document.getElementById('error-msg');
        const btn = loginForm.querySelector('button[type="submit"]');

        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;

        errorEl.classList.remove('visible');
        btn.disabled = true;
        btn.textContent = 'Signing in...';

        try {
            await apiCall('/auth/login', {
                method: 'POST',
                body: JSON.stringify({ email, password }),
            });
            // Redirect to saved intent or dashboard
            const pending = sessionStorage.getItem('pendingSave');
            if (pending) { sessionStorage.removeItem('pendingSave'); window.location.href = pending; }
            else { window.location.href = '/dashboard'; }
        } catch (err) {
            errorEl.textContent = err.message;
            errorEl.classList.add('visible');
        } finally {
            btn.disabled = false;
            btn.textContent = 'Sign In';
        }
    });
}

// ── Dashboard ──

const dashboardPage = document.getElementById('dashboard-page');
if (dashboardPage) {
    loadDashboard();
}

async function loadDashboard() {
    try {
        const user = await apiCall('/auth/me');
        document.getElementById('user-name').textContent = user.display_name || user.email;

        const profile = await apiCall('/profile');
        renderProfileSummary(profile);

        const completeness = await apiCall('/profile/completeness');
        renderCompleteness(completeness);

        // Load saved opportunities
        loadDashboardSaved();

        // Try to get match counts from saved profile
        try {
            const matchData = await apiCall('/profile/match', { method: 'POST' });
            renderMatchStats(matchData.counts);
        } catch {
            // Matching may fail if profile is incomplete
        }
    } catch (err) {
        window.location.href = '/login';
    }
}

async function loadDashboardSaved() {
    const list = document.getElementById('saved-list');
    try {
        const data = await apiCall('/saved?limit=5');
        renderDashboardSaved(data.items, data.total);
    } catch {
        if (list) {
            list.innerHTML = '<p class="error" style="color:#dc2626; font-size:0.9rem">Failed to load saved opportunities. <button onclick="loadDashboardSaved()" style="color:#c2410c; text-decoration:underline; background:none; border:none; cursor:pointer">Retry</button></p>';
        }
    }
}

function renderDashboardSaved(items, total) {
    const list = document.getElementById('saved-list');
    const empty = document.getElementById('saved-empty');
    const countBadge = document.getElementById('saved-count');
    const countBadgeQA = document.getElementById('saved-count-qa');
    const moreLink = document.getElementById('saved-more-link');
    if (!list) return;

    if (countBadge) countBadge.textContent = total || 0;
    if (countBadgeQA) countBadgeQA.textContent = total || 0;

    if (!items || items.length === 0) {
        list.classList.add('hidden');
        if (empty) empty.classList.remove('hidden');
        if (moreLink) moreLink.classList.add('hidden');
        return;
    }

    if (empty) empty.classList.add('hidden');
    list.classList.remove('hidden');
    if (moreLink && total > 5) moreLink.classList.remove('hidden');

    list.innerHTML = items.map(item => {
        const opp = item.opportunity || {};
        const deadlineBadge = getDeadlineBadgeClass(item.deadline_state);
        const staleLabel = item.saved_after_update ? '<span class="stale-badge">Updated</span>' : '';
        return `
            <div class="saved-item">
                <div class="saved-item-info">
                    <a href="/opportunities/${escapeHtml(opp.slug || '')}" class="saved-item-name">${escapeHtml(opp.name || 'Opportunity')}</a>
                    <span class="saved-item-meta">
                        <span class="saved-item-category">${escapeHtml(opp.category?.name || '')}</span>
                        ${item.deadline_label ? `<span class="saved-item-deadline ${deadlineBadge}">${escapeHtml(item.deadline_label)}</span>` : ''}
                        ${staleLabel}
                    </span>
                </div>
                <button class="btn btn-sm unsave-btn" data-id="${item.opportunity_id}" aria-label="Remove ${escapeHtml(opp.name || 'opportunity')} from saved" title="Remove from saved">✕</button>
            </div>
        `;
    }).join('');

    attachUnsaveHandlers(list, loadDashboardSaved);
}

function renderProfileSummary(profile) {
    const container = document.getElementById('profile-summary');
    if (!container) return;

    const fields = [
        ['Interests', (profile.interests || []).join(', ') || 'Not set'],
        ['State', profile.state || 'Not set'],
        ['Education', profile.education_level || 'Not set'],
        ['Category', profile.category || 'Not set'],
        ['Employment', profile.employment_status || 'Not set'],
    ];

    if (profile.has_business) {
        fields.push(['Business Stage', profile.business_stage || 'Not set']);
        fields.push(['Capital', profile.business_capital || 'Not set']);
    }

    container.innerHTML = fields.map(([label, value]) =>
        `<div class="profile-field"><span class="label">${escapeHtml(label)}</span><span class="value">${escapeHtml(value)}</span></div>`
    ).join('');
}

function renderCompleteness(data) {
    const bar = document.getElementById('completeness-fill');
    const text = document.getElementById('completeness-text');
    if (!bar || !text) return;

    const pct = data.percentage || 0;
    bar.style.width = `${pct}%`;
    bar.className = `fill ${pct >= 80 ? 'high' : pct >= 50 ? 'medium' : ''}`;
    text.textContent = `${Math.round(pct)}% complete`;

    const missingEl = document.getElementById('missing-fields');
    if (missingEl && data.missing_fields && data.missing_fields.length > 0) {
        missingEl.innerHTML = data.missing_fields.slice(0, 3).map(f =>
            `<li>Add your ${escapeHtml(f.display.toLowerCase())} to discover more opportunities.</li>`
        ).join('');
    }
}

function renderMatchStats(counts) {
    const container = document.getElementById('match-stats');
    if (!container) return;

    container.innerHTML = `
        <div class="stat">${counts.likely_match || 0}</div>
        <div class="stat-label">Likely matches</div>
        <div class="stat" style="margin-top:1rem">${counts.potential_match || 0}</div>
        <div class="stat-label">Potential matches</div>
        <div class="stat" style="margin-top:1rem;color:#d97706">${counts.insufficient_information || 0}</div>
        <div class="stat-label">Need more info</div>
    `;
}

// ── Saved Opportunities Page ──

const savedPage = document.querySelector('.saved-page');
if (savedPage) {
    loadSavedPage();
    initSavedFilters();
}

let savedCurrentCategory = '';
let savedCurrentSort = 'saved_desc';
let savedCurrentPage = 1;
const savedPageSize = 20;

function initSavedFilters() {
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            savedCurrentCategory = btn.dataset.category;
            savedCurrentPage = 1;
            loadSavedPage();
        });
    });

    const sortSelect = document.getElementById('sort-select');
    if (sortSelect) {
        sortSelect.addEventListener('change', () => {
            savedCurrentSort = sortSelect.value;
            savedCurrentPage = 1;
            loadSavedPage();
        });
    }

    const prevBtn = document.getElementById('prev-page');
    const nextBtn = document.getElementById('next-page');
    if (prevBtn) prevBtn.addEventListener('click', () => { savedCurrentPage--; loadSavedPage(); });
    if (nextBtn) nextBtn.addEventListener('click', () => { savedCurrentPage++; loadSavedPage(); });
}

async function loadSavedPage() {
    const results = document.getElementById('saved-results');
    const empty = document.getElementById('saved-page-empty');
    const pagination = document.getElementById('saved-pagination');

    try {
        const offset = (savedCurrentPage - 1) * savedPageSize;
        let url = `/saved?limit=${savedPageSize}&offset=${offset}&sort=${savedCurrentSort}`;
        if (savedCurrentCategory) url += `&category=${savedCurrentCategory}`;

        const data = await apiCall(url);

        if (!data.items || data.items.length === 0) {
            results.classList.add('hidden');
            if (empty) empty.classList.remove('hidden');
            if (pagination) pagination.classList.add('hidden');
            return;
        }

        if (empty) empty.classList.add('hidden');
        results.classList.remove('hidden');

        results.innerHTML = data.items.map(item => {
            const opp = item.opportunity || {};
            const deadlineBadge = getDeadlineBadgeClass(item.deadline_state);
            const staleLabel = item.saved_after_update ? '<span class="stale-badge">Updated</span>' : '';
            const statusBadge = opp.status === 'closed' ? '<span class="status-badge closed">Closed</span>' :
                               opp.status === 'upcoming' ? '<span class="status-badge upcoming">Upcoming</span>' : '';
            return `
                <div class="saved-card">
                    <div class="saved-card-header">
                        <a href="/opportunities/${escapeHtml(opp.slug || '')}" class="saved-card-title">${escapeHtml(opp.name || 'Opportunity')}</a>
                        <div class="saved-card-badges">
                            ${opp.category?.name ? `<span class="category-badge">${escapeHtml(opp.category.name)}</span>` : ''}
                            ${statusBadge}
                            ${item.deadline_label ? `<span class="deadline-badge ${deadlineBadge}">${escapeHtml(item.deadline_label)}</span>` : ''}
                            ${staleLabel}
                        </div>
                    </div>
                    <div class="saved-card-body">
                        ${opp.source_organization ? `<span class="saved-card-org">${escapeHtml(opp.source_organization)}</span>` : ''}
                        ${opp.verification_status ? `<span class="saved-card-verify">${escapeHtml(opp.verification_status)}</span>` : ''}
                        <span class="saved-card-date">Saved ${formatDate(item.created_at)}</span>
                    </div>
                    <div class="saved-card-actions">
                        <a href="/opportunities/${escapeHtml(opp.slug || '')}" class="btn btn-primary btn-sm">Open</a>
                        <button class="btn btn-secondary btn-sm unsave-btn" data-id="${item.opportunity_id}" aria-label="Remove ${escapeHtml(opp.name || 'opportunity')} from saved">Remove</button>
                    </div>
                </div>
            `;
        }).join('');

        // Pagination
        const totalPages = Math.ceil(data.total / savedPageSize);
        if (pagination) {
            if (totalPages > 1) {
                pagination.classList.remove('hidden');
                const prevBtn = document.getElementById('prev-page');
                const nextBtn = document.getElementById('next-page');
                const pageInfo = document.getElementById('page-info');
                if (prevBtn) prevBtn.disabled = savedCurrentPage <= 1;
                if (nextBtn) nextBtn.disabled = savedCurrentPage >= totalPages;
                if (pageInfo) pageInfo.textContent = `Page ${savedCurrentPage} of ${totalPages}`;
            } else {
                pagination.classList.add('hidden');
            }
        }

        attachUnsaveHandlers(results, loadSavedPage);
    } catch (err) {
        results.innerHTML = `<p class="error">Failed to load saved opportunities: ${escapeHtml(err.message)}</p>`;
    }
}

// ── Profile Edit ──

const profileForm = document.getElementById('profile-form');
if (profileForm) {
    loadProfileForEdit();

    profileForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const errorEl = document.getElementById('error-msg');
        const successEl = document.getElementById('success-msg');
        const btn = profileForm.querySelector('button[type="submit"]');

        errorEl.classList.remove('visible');
        successEl.classList.remove('visible');
        btn.disabled = true;
        btn.textContent = 'Saving...';

        try {
            const formData = new FormData(profileForm);
            const interests = formData.getAll('interests');
            const businessIndustries = formData.getAll('business_industries');

            const profile = {
                interests,
                state: formData.get('state') || null,
                education_level: formData.get('education_level') || null,
                category: formData.get('category') || null,
                employment_status: formData.get('employment_status') || null,
                has_business: formData.get('has_business') === 'on',
                business_stage: formData.get('business_stage') || null,
                business_capital: formData.get('business_capital') || null,
                business_industries: businessIndustries.length > 0 ? businessIndustries : null,
            };

            const dob = formData.get('date_of_birth');
            if (dob) profile.date_of_birth = dob;

            await apiCall('/profile', {
                method: 'PUT',
                body: JSON.stringify(profile),
            });

            successEl.textContent = 'Profile saved successfully!';
            successEl.classList.add('visible');
        } catch (err) {
            errorEl.textContent = err.message;
            errorEl.classList.add('visible');
        } finally {
            btn.disabled = false;
            btn.textContent = 'Save Profile';
        }
    });
}

async function loadProfileForEdit() {
    try {
        // Populate state select from shared list
        const stateSelect = document.getElementById('state');
        if (stateSelect && stateSelect.options.length <= 1) {
            INDIAN_STATES.forEach(s => {
                const opt = document.createElement('option');
                opt.value = s;
                opt.textContent = s;
                stateSelect.appendChild(opt);
            });
        }

        const profile = await apiCall('/profile');

        const fields = ['state', 'education_level', 'category', 'employment_status',
                        'business_stage', 'business_capital', 'date_of_birth'];
        fields.forEach(f => {
            const el = document.getElementById(f);
            if (el && profile[f]) el.value = profile[f];
        });

        if (profile.interests) {
            profile.interests.forEach(interest => {
                const cb = document.querySelector(`input[name="interests"][value="${interest}"]`);
                if (cb) cb.checked = true;
            });
        }

        if (profile.has_business) {
            const cb = document.getElementById('has_business');
            if (cb) cb.checked = true;
            const bizFields = document.getElementById('business-fields');
            if (bizFields) bizFields.style.display = 'block';
        }

        if (profile.business_industries) {
            profile.business_industries.forEach(ind => {
                const cb = document.querySelector(`input[name="business_industries"][value="${ind}"]`);
                if (cb) cb.checked = true;
            });
        }
    } catch {
        window.location.href = '/login';
    }
}

// ── Password Change ──

const passwordForm = document.getElementById('password-form');
if (passwordForm) {
    passwordForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const errorEl = document.getElementById('password-error');
        const successEl = document.getElementById('password-success');
        const btn = passwordForm.querySelector('button[type="submit"]');

        errorEl.classList.remove('visible');
        successEl.classList.remove('visible');

        const currentPassword = document.getElementById('current-password').value;
        const newPassword = document.getElementById('new-password').value;
        const confirmNew = document.getElementById('confirm-new-password').value;

        if (newPassword.length < 8) {
            errorEl.textContent = 'New password must be at least 8 characters';
            errorEl.classList.add('visible');
            return;
        }
        if (!/[A-Z]/.test(newPassword)) {
            errorEl.textContent = 'New password must contain at least one uppercase letter';
            errorEl.classList.add('visible');
            return;
        }
        if (!/[0-9]/.test(newPassword)) {
            errorEl.textContent = 'New password must contain at least one digit';
            errorEl.classList.add('visible');
            return;
        }
        if (newPassword !== confirmNew) {
            errorEl.textContent = 'New passwords do not match';
            errorEl.classList.add('visible');
            return;
        }

        btn.disabled = true;

        try {
            await apiCall('/profile/change-password', {
                method: 'POST',
                body: JSON.stringify({
                    current_password: currentPassword,
                    new_password: newPassword,
                    confirm_password: confirmNew,
                }),
            });
            successEl.textContent = 'Password changed successfully!';
            successEl.classList.add('visible');
            passwordForm.reset();
        } catch (err) {
            errorEl.textContent = err.message;
            errorEl.classList.add('visible');
        } finally {
            btn.disabled = false;
            btn.textContent = 'Change Password';
        }
    });
}

// ── Account Deletion ──

const deleteBtn = document.getElementById('delete-account-btn');
if (deleteBtn) {
    deleteBtn.addEventListener('click', async () => {
        if (!confirm('Are you sure you want to delete your account? This action cannot be undone.')) return;
        if (!confirm('This will permanently delete your account and profile. Continue?')) return;

        try {
            await apiCall('/profile/account', { method: 'DELETE' });
            window.location.href = '/';
        } catch (err) {
            alert('Failed to delete account: ' + err.message);
        }
    });
}

// ── Logout ──

const logoutBtn = document.getElementById('logout-btn');
if (logoutBtn) {
    logoutBtn.addEventListener('click', async (e) => {
        e.preventDefault();
        try {
            await apiCall('/auth/logout', { method: 'POST' });
        } catch {
            // Ignore errors, redirect anyway
        }
        window.location.href = '/';
    });
}

// ── HTML escaping (XSS prevention) ──

function escapeHtml(str) {
    if (!str) return '';
    const map = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#x27;' };
    return String(str).replace(/[&<>"']/g, c => map[c]);
}

// ── Shared utilities ──

function getDeadlineBadgeClass(state) {
    switch (state) {
        case 'closing_soon': return 'deadline-soon';
        case 'open': return 'deadline-ok';
        case 'upcoming': return 'deadline-upcoming';
        case 'closed': return 'deadline-closed';
        default: return '';
    }
}

function formatDate(dateStr) {
    if (!dateStr) return '';
    const d = new Date(dateStr);
    return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
}

function attachUnsaveHandlers(container, reloadFn) {
    container.querySelectorAll('.unsave-btn').forEach(btn => {
        btn.addEventListener('click', async () => {
            const oppId = btn.dataset.id;
            btn.disabled = true;
            try {
                await apiCall(`/saved/${oppId}`, { method: 'DELETE' });
                showToast('Removed from saved opportunities');
                reloadFn();
            } catch (err) {
                showToast(err.message, 'error');
                btn.disabled = false;
            }
        });
    });
}

// ── Toast notification ──

function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
}

// ── Opportunity Page Save Button ──

const oppSaveBtn = document.getElementById('opp-save-btn');
if (oppSaveBtn) {
    initOpportunitySaveButton();
}

async function initOpportunitySaveButton() {
    const oppId = oppSaveBtn.dataset.opportunityId;
    const oppName = oppSaveBtn.dataset.opportunityName || 'this opportunity';

    // Check if logged in by trying /auth/me
    let isLoggedIn = false;
    try {
        await apiCall('/auth/me');
        isLoggedIn = true;
    } catch {
        // Not logged in
    }

    if (!isLoggedIn) {
        oppSaveBtn.textContent = 'Save';
        oppSaveBtn.setAttribute('aria-label', `Save ${oppName}`);
        oppSaveBtn.addEventListener('click', () => {
            // Store save intent for post-login redirect
            const oppUrl = window.location.pathname + window.location.search;
            try { sessionStorage.setItem('pendingSave', oppUrl); } catch {}
            showToast('Create an account to save opportunities.', 'info');
            setTimeout(() => { window.location.href = '/register'; }, 1500);
        });
        return;
    }

    // Check saved state
    try {
        const data = await apiCall(`/saved/check/${oppId}`);
        updateSaveButtonUI(oppSaveBtn, data.saved, oppName, oppId);
    } catch {
        // Default to unsaved state
        updateSaveButtonUI(oppSaveBtn, false, oppName, oppId);
    }
}

function updateSaveButtonUI(btn, isSaved, oppName, oppId) {
    if (isSaved) {
        btn.textContent = 'Saved';
        btn.classList.add('saved');
        btn.setAttribute('aria-label', `Remove ${oppName} from saved opportunities`);
    } else {
        btn.textContent = 'Save';
        btn.classList.remove('saved');
        btn.setAttribute('aria-label', `Save ${oppName}`);
    }

    btn.onclick = async () => {
        btn.disabled = true;
        try {
            if (isSaved) {
                await apiCall(`/saved/${oppId}`, { method: 'DELETE' });
                showToast('Removed from saved opportunities');
                updateSaveButtonUI(btn, false, oppName, oppId);
            } else {
                await apiCall(`/saved/${oppId}`, { method: 'POST' });
                showToast('Opportunity saved!');
                updateSaveButtonUI(btn, true, oppName, oppId);
            }
        } catch (err) {
            showToast(err.message, 'error');
        } finally {
            btn.disabled = false;
        }
    };
}
