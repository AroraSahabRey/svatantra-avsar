/**
 * Configuration — Centralized frontend configuration.
 * 
 * Switch between DEMO and API modes by changing the MODE constant.
 * All API calls go through this module.
 */

const CONFIG = {
    // Mode: always 'api' — no demo mode
    mode: 'api',

    // Backend API URL — empty string = same origin (works in production and local dev when served by FastAPI)
    apiBaseUrl: '',
    apiVersion: '/api',

    // Feature flags
    enableHealthCheck: false,
};

// ── Profile Field Contract ──

/**
 * Canonical profile API schema (snake_case).
 * This is the single source of truth for API field names.
 */
export const PROFILE_FIELDS = {
    INTERESTS: 'interests',
    DATE_OF_BIRTH: 'date_of_birth',
    STATE: 'state',
    DISTRICT: 'district',
    EDUCATION_LEVEL: 'education_level',
    EDUCATION_STREAM: 'education_stream',
    CATEGORY: 'category',
    EMPLOYMENT_STATUS: 'employment_status',
    HAS_BUSINESS: 'has_business',
    BUSINESS_STAGE: 'business_stage',
    BUSINESS_INDUSTRIES: 'business_industries',
    BUSINESS_CAPITAL: 'business_capital',
};

/**
 * Valid enum values for profile fields.
 */
export const VALID_VALUES = {
    EDUCATION_LEVEL: ['below_10th', '10th', '12th', 'diploma', 'undergraduate', 'graduate', 'postgraduate', 'doctorate'],
    CATEGORY: ['general', 'obc', 'sc', 'st', 'ews', 'ph', 'ex_servicemen'],
    EMPLOYMENT_STATUS: ['student', 'employed', 'self_employed', 'business_owner', 'looking_for_work', 'other'],
    BUSINESS_STAGE: ['exploring', 'planning', 'operating', 'expanding'],
    BUSINESS_CAPITAL: ['under_1l', '1l_5l', '5l_10l', '10l_25l', '25l_plus'],
};

/**
 * Canonical list of Indian states and union territories.
 * Single source of truth — reuse in onboarding, profile edit, etc.
 */
export const INDIAN_STATES = [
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

/**
 * Map frontend camelCase field names to backend snake_case.
 */
const FIELD_NAME_MAP = {
    dateOfBirth: 'date_of_birth',
    education: 'education_level',
    educationStream: 'education_stream',
    employmentStatus: 'employment_status',
    hasBusiness: 'has_business',
    businessStage: 'business_stage',
    businessIndustries: 'business_industries',
    businessCapital: 'business_capital',
};

/**
 * Serialize frontend profile to backend API format.
 * This is the SINGLE transformation layer between frontend and backend.
 * 
 * @param {object} frontendProfile - Profile from onboarding engine (camelCase)
 * @returns {object} Backend API profile (snake_case)
 */
export function serializeProfile(frontendProfile) {
    const apiProfile = {};

    for (const [key, value] of Object.entries(frontendProfile)) {
        const apiKey = FIELD_NAME_MAP[key] || key;
        apiProfile[apiKey] = value;
    }

    // Ensure interests is always an array
    if (!Array.isArray(apiProfile.interests)) {
        apiProfile.interests = [];
    }

    // Ensure business_industries is always an array
    if (!Array.isArray(apiProfile.business_industries)) {
        apiProfile.business_industries = [];
    }

    // Remove null/undefined optional fields to keep payload clean
    const cleanProfile = {};
    for (const [key, value] of Object.entries(apiProfile)) {
        if (value !== null && value !== undefined) {
            cleanProfile[key] = value;
        }
    }

    return cleanProfile;
}

/**
 * Validate profile fields against expected values.
 * Returns { valid: boolean, errors: string[] }.
 * 
 * @param {object} profile - Backend format profile (snake_case)
 * @returns {{ valid: boolean, errors: string[] }}
 */
export function validateProfile(profile) {
    const errors = [];

    if (profile.interests && profile.interests.length === 0) {
        errors.push('At least one interest is required');
    }

    if (profile.education_level && !VALID_VALUES.EDUCATION_LEVEL.includes(profile.education_level)) {
        errors.push(`education_level must be one of: ${VALID_VALUES.EDUCATION_LEVEL.join(', ')}`);
    }

    if (profile.category && !VALID_VALUES.CATEGORY.includes(profile.category)) {
        errors.push(`category must be one of: ${VALID_VALUES.CATEGORY.join(', ')}`);
    }

    if (profile.employment_status && !VALID_VALUES.EMPLOYMENT_STATUS.includes(profile.employment_status)) {
        errors.push(`employment_status must be one of: ${VALID_VALUES.EMPLOYMENT_STATUS.join(', ')}`);
    }

    if (profile.business_stage && !VALID_VALUES.BUSINESS_STAGE.includes(profile.business_stage)) {
        errors.push(`business_stage must be one of: ${VALID_VALUES.BUSINESS_STAGE.join(', ')}`);
    }

    if (profile.business_capital && !VALID_VALUES.BUSINESS_CAPITAL.includes(profile.business_capital)) {
        errors.push(`business_capital must be one of: ${VALID_VALUES.BUSINESS_CAPITAL.join(', ')}`);
    }

    return { valid: errors.length === 0, errors };
}

/**
 * Get the current mode.
 * @returns {'demo'|'api'}
 */
export function getMode() {
    return CONFIG.mode;
}

/**
 * Set the mode.
 * @param {'demo'|'api'} mode
 */
export function setMode(mode) {
    if (mode !== 'demo' && mode !== 'api') {
        throw new Error(`Invalid mode: ${mode}. Must be 'demo' or 'api'.`);
    }
    CONFIG.mode = mode;
}

/**
 * Get the full API URL for an endpoint.
 * @param {string} endpoint 
 * @returns {string}
 */
export function getApiUrl(endpoint) {
    return `${CONFIG.apiBaseUrl}${CONFIG.apiVersion}${endpoint}`;
}

/**
 * Get the backend base URL.
 * @returns {string}
 */
export function getBaseUrl() {
    return CONFIG.apiBaseUrl;
}

/**
 * Set the backend base URL.
 * @param {string} url 
 */
export function setBaseUrl(url) {
    CONFIG.apiBaseUrl = url;
}

/**
 * Check if running in API mode.
 * @returns {boolean}
 */
export function isApiMode() {
    return CONFIG.mode === 'api';
}

/**
 * Check if running in demo mode.
 * @returns {boolean}
 */
export function isDemoMode() {
    return CONFIG.mode === 'demo';
}

// Try to read mode from URL parameter or localStorage
(function initFromEnvironment() {
    if (typeof window === 'undefined') return;

    // Check URL parameter: ?mode=api
    const params = new URLSearchParams(window.location.search);
    const modeParam = params.get('mode');
    if (modeParam === 'api' || modeParam === 'demo') {
        CONFIG.mode = modeParam;
        return;
    }

    // Check localStorage
    const storedMode = localStorage.getItem('ioe_mode');
    if (storedMode === 'api' || storedMode === 'demo') {
        CONFIG.mode = storedMode;
        return;
    }

    // Check data attribute on script tag: <script data-mode="api" src="...">
    const currentScript = document.currentScript;
    if (currentScript) {
        const scriptMode = currentScript.getAttribute('data-mode');
        if (scriptMode === 'api' || scriptMode === 'demo') {
            CONFIG.mode = scriptMode;
        }
    }
})();
