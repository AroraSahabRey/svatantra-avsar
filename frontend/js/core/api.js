/**
 * API Client — Frontend module for communicating with the backend.
 * Always uses live API mode — no demo data.
 */

import { getApiUrl, serializeProfile, validateProfile } from './config.js';

// ── HTTP Client ──

async function apiRequest(endpoint, options = {}) {
    const url = getApiUrl(endpoint);
    const controller = new AbortController();
    const timeout = options.timeout || 30000;

    const timeoutId = setTimeout(() => controller.abort(), timeout);

    try {
        const response = await fetch(url, {
            ...options,
            signal: controller.signal,
            credentials: 'include',
            headers: {
                'Content-Type': 'application/json',
                ...options.headers,
            },
        });

        clearTimeout(timeoutId);

        if (!response.ok) {
            const errorBody = await response.json().catch(() => ({}));
            const error = new Error(errorBody.detail || errorBody.message || `HTTP ${response.status}`);
            error.status = response.status;
            error.body = errorBody;
            throw error;
        }

        return await response.json();
    } catch (err) {
        clearTimeout(timeoutId);

        if (err.name === 'AbortError') {
            const timeoutErr = new Error('Request timed out. Please try again.');
            timeoutErr.code = 'TIMEOUT';
            throw timeoutErr;
        }

        if (!navigator.onLine) {
            const offlineErr = new Error('No internet connection. Please check your network.');
            offlineErr.code = 'OFFLINE';
            throw offlineErr;
        }

        throw err;
    }
}

// ── Live API Functions ──

export async function fetchCategories() {
    return apiRequest('/categories');
}

export async function fetchOpportunities(params = {}) {
    const query = new URLSearchParams();
    if (params.category) query.set('category', params.category);
    if (params.state) query.set('state', params.state);
    if (params.search) query.set('search', params.search);
    if (params.page) query.set('page', params.page);
    if (params.per_page) query.set('per_page', params.per_page);
    const qs = query.toString();
    return apiRequest(`/opportunities${qs ? '?' + qs : ''}`);
}

export async function fetchOpportunity(slug) {
    return apiRequest(`/opportunities/${encodeURIComponent(slug)}`);
}

export async function fetchMatches(profile, categories = []) {
    const validation = validateProfile(profile);
    if (!validation.valid) {
        const err = new Error(`Invalid profile: ${validation.errors.join(', ')}`);
        err.code = 'VALIDATION_ERROR';
        err.errors = validation.errors;
        throw err;
    }

    const apiProfile = serializeProfile(profile);

    const query = new URLSearchParams();
    categories.forEach(c => query.append('categories', c));
    const qs = query.toString();
    return apiRequest(`/matches${qs ? '?' + qs : ''}`, {
        method: 'POST',
        body: JSON.stringify(apiProfile),
    });
}

export async function fetchHealth() {
    return apiRequest('/health', { timeout: 5000 });
}

// ── Saved Opportunities ──

async function fetchSavedCheck(opportunityId) {
    const response = await fetch(`${getApiUrl('')}/saved/check/${opportunityId}`, {
        credentials: 'include',
    });
    if (!response.ok) return { saved: false };
    return response.json();
}

async function fetchSaveOpportunity(opportunityId) {
    const response = await fetch(`${getApiUrl('')}/saved/${opportunityId}`, {
        method: 'POST',
        credentials: 'include',
        headers: { 'Content-Type': 'application/json' },
    });
    if (response.status === 201 || response.status === 200) return response.json();
    if (response.status === 401) return { error: 'unauthorized' };
    return null;
}

async function fetchUnsaveOpportunity(opportunityId) {
    const response = await fetch(`${getApiUrl('')}/saved/${opportunityId}`, {
        method: 'DELETE',
        credentials: 'include',
    });
    if (response.ok || response.status === 204) return true;
    if (response.status === 401) return { error: 'unauthorized' };
    return null;
}

async function fetchSavedCount() {
    const response = await fetch(`${getApiUrl('')}/saved/count`, {
        credentials: 'include',
    });
    if (!response.ok) return { count: 0 };
    return response.json();
}

// ── Search ──

async function fetchSearch(query, params = {}) {
    const searchParams = new URLSearchParams({ q: query, ...params });
    const response = await fetch(`${getApiUrl('')}/search?${searchParams}`, {
        credentials: 'include',
    });
    if (!response.ok) return { results: [], total: 0 };
    return response.json();
}

// ── Unified API (live only) ──

export const api = {
    getMode: () => 'api',

    getCategories: () => fetchCategories(),

    getOpportunities: (params) => fetchOpportunities(params),

    getOpportunity: (slug) => fetchOpportunity(slug),

    getMatches: (profile, categories) => fetchMatches(profile, categories),

    getHealth: () => fetchHealth(),

    checkSaved: (opportunityId) => fetchSavedCheck(opportunityId),

    saveOpportunity: (opportunityId) => fetchSaveOpportunity(opportunityId),

    unsaveOpportunity: (opportunityId) => fetchUnsaveOpportunity(opportunityId),

    getSavedCount: () => fetchSavedCount(),

    search: (query, params) => fetchSearch(query, params),
};
