/**
 * OnboardingEngine — Multi-step profile questionnaire
 * Manages state, steps, validation, conditional logic, and transitions
 */

import { INDIAN_STATES } from '../core/config.js';

const STATES = INDIAN_STATES;

const EDUCATION_LABELS = {
    below_10th: 'Below 10th',
    '10th': '10th Pass',
    '12th': '12th Pass',
    diploma: 'Diploma',
    undergraduate: 'Undergraduate',
    graduate: 'Graduate',
    postgraduate: 'Postgraduate',
    doctorate: 'Doctorate'
};

const CATEGORY_LABELS = {
    general: 'General',
    obc: 'OBC',
    sc: 'SC',
    st: 'ST',
    ews: 'EWS',
    ph: 'Persons with Disabilities',
    ex_servicemen: 'Ex-Servicemen',
};

const EMPLOYMENT_LABELS = {
    student: 'Student',
    employed: 'Employed',
    self_employed: 'Self-employed',
    business_owner: 'Business owner',
    looking_for_work: 'Looking for work',
    other: 'Other'
};

const BUSINESS_STAGE_LABELS = {
    exploring: 'Just exploring',
    planning: 'Planning to start',
    operating: 'Already operating',
    expanding: 'Looking to expand'
};

const INDUSTRY_LABELS = {
    food: 'Food & Agriculture',
    manufacturing: 'Manufacturing',
    retail: 'Retail & Trading',
    services: 'Services',
    technology: 'Technology',
    education: 'Education',
    healthcare: 'Healthcare',
    other: 'Other'
};

const CAPITAL_LABELS = {
    under_1l: 'Under ₹1 lakh',
    '1l_5l': '₹1–5 lakh',
    '5l_10l': '₹5–10 lakh',
    '10l_25l': '₹10–25 lakh',
    '25l_plus': '₹25 lakh+'
};

export class OnboardingEngine {
    constructor(options = {}) {
        this.onComplete = options.onComplete || (() => {});

        this.profile = {
            interests: [],
            dateOfBirth: null,
            state: null,
            education: null,
            category: null,
            employmentStatus: null,
            businessStage: null,
            businessIndustries: [],
            businessCapital: null
        };

        this.steps = this.buildSteps();
        this.currentStepIndex = 0;

        this.dom = {
            progressText: document.getElementById('progress-text'),
            progressFill: document.getElementById('progress-fill'),
            btnBack: document.getElementById('btn-back'),
            btnContinue: document.getElementById('btn-continue'),
            actionsBar: document.getElementById('actions-bar')
        };

        this.prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

        this.init();
    }

    buildSteps() {
        const base = ['interests', 'age', 'state', 'education'];
        const conditional = [];
        const hasBusiness = this.profile.interests.includes('business');
        if (hasBusiness) conditional.push('business');
        return [...base, ...conditional, 'category', 'employment', 'review'];
    }

    recalcSteps() {
        const base = ['interests', 'age', 'state', 'education'];
        const conditional = [];
        if (this.profile.interests.includes('business')) conditional.push('business');
        return [...base, ...conditional, 'category', 'employment', 'review'];
    }

    init() {
        this.dom.btnContinue.addEventListener('click', () => this.next());
        this.dom.btnBack.addEventListener('click', () => this.prev());

        document.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.target.closest('.select-search')) {
                e.preventDefault();
                this.next();
            }
        });

        this.initOptions();
        this.initStateSearch();
        this.initDateInput();
        this.renderStep();
    }

    /* ── Option selection ── */
    initOptions() {
        document.querySelectorAll('.option-card[data-field], .option-compact[data-field]').forEach(card => {
            const handler = (e) => {
                if (e.type === 'keydown' && e.key !== ' ' && e.key !== 'Enter') return;
                if (e.type === 'keydown') e.preventDefault();

                const field = card.dataset.field;
                const value = card.dataset.value;
                const isCheckbox = card.classList.contains('option-card--checkbox') ||
                                   card.classList.contains('option-compact') && card.closest('.option-grid--2col') && field === 'businessIndustries';

                if (isCheckbox || field === 'interests' || field === 'businessIndustries') {
                    this.toggleArrayField(field, value);
                    card.classList.toggle('option-card--selected');
                } else {
                    this.selectSingleField(field, value, card);
                }
            };

            card.addEventListener('click', handler);
            card.addEventListener('keydown', handler);
        });
    }

    toggleArrayField(field, value) {
        const arr = this.profile[field];
        const idx = arr.indexOf(value);
        if (idx === -1) arr.push(value);
        else arr.splice(idx, 1);
    }

    selectSingleField(field, value, card) {
        const group = card.closest('.option-grid, .option-grid--2col');
        group.querySelectorAll('[data-field]').forEach(c => c.classList.remove('option-card--selected'));
        card.classList.add('option-card--selected');
        this.profile[field] = value;
    }

    /* ── State search ── */
    initStateSearch() {
        const input = document.getElementById('state-search');
        const list = document.getElementById('state-list');
        const hidden = document.getElementById('state-value');
        if (!input || !list) return;

        const renderList = (filter = '') => {
            const filtered = STATES.filter(s => s.toLowerCase().includes(filter.toLowerCase()));
            list.innerHTML = filtered.length
                ? filtered.map(s => `<div class="select-search__option${this.profile.state === s ? ' select-search__option--selected' : ''}" role="option" data-state="${s}">${s}</div>`).join('')
                : '<div class="select-search__empty">No states found</div>';
        };

        input.addEventListener('focus', () => {
            renderList(input.value);
            list.classList.add('select-search__list--open');
        });

        input.addEventListener('input', () => {
            renderList(input.value);
        });

        list.addEventListener('click', (e) => {
            const option = e.target.closest('[data-state]');
            if (!option) return;
            const state = option.dataset.state;
            this.profile.state = state;
            input.value = state;
            hidden.value = state;
            list.classList.remove('select-search__list--open');

            list.querySelectorAll('.select-search__option').forEach(o => o.classList.remove('select-search__option--selected'));
            option.classList.add('select-search__option--selected');
        });

        document.addEventListener('click', (e) => {
            if (!e.target.closest('.select-search')) {
                list.classList.remove('select-search__list--open');
            }
        });
    }

    /* ── Date input ── */
    initDateInput() {
        const input = document.getElementById('dob-input');
        if (!input) return;

        input.addEventListener('change', () => {
            if (input.value) {
                this.profile.dateOfBirth = input.value;
            }
        });
    }

    /* ── Step navigation ── */
    getStepName() {
        return this.steps[this.currentStepIndex];
    }

    next() {
        const step = this.getStepName();

        if (!this.validate(step)) return;

        if (step === 'review') {
            this.dom.actionsBar.style.display = 'none';
            this.onComplete(this.profile);
            return;
        }

        if (step === 'interests') {
            this.steps = this.recalcSteps();
        }

        this.animateTransition(() => {
            this.currentStepIndex++;
            this.renderStep();
        });
    }

    prev() {
        if (this.currentStepIndex === 0) return;

        this.animateTransition(() => {
            this.currentStepIndex--;
            this.renderStep();
        }, true);
    }

    animateTransition(callback, isBack = false) {
        const current = document.querySelector('.step--active');
        if (!current || this.prefersReducedMotion) {
            callback();
            return;
        }

        current.classList.add('step--exit');
        setTimeout(() => {
            current.classList.remove('step--active', 'step--exit');
            callback();
        }, 180);
    }

    renderStep() {
        const stepName = this.getStepName();

        this.steps.forEach(s => {
            const el = document.querySelector(`[data-step="${s}"]`);
            if (el) el.classList.remove('step--active');
        });

        const active = document.querySelector(`[data-step="${stepName}"]`);
        if (active) {
            active.classList.add('step--active');
            const heading = active.querySelector('.step__question');
            if (heading) heading.setAttribute('tabindex', '-1');
            if (heading && !this.prefersReducedMotion) heading.focus();
        }

        this.dom.btnBack.style.display = this.currentStepIndex === 0 ? 'none' : 'flex';

        const total = this.steps.length;
        const current = this.currentStepIndex + 1;
        this.dom.progressText.textContent = `Step ${current} of ${total}`;
        this.dom.progressFill.style.width = `${(current / total) * 100}%`;

        if (stepName === 'review') {
            this.renderReview();
            this.dom.btnContinue.textContent = 'Find My Opportunities →';
        } else {
            this.dom.btnContinue.textContent = 'Continue →';
        }

        this.dom.actionsBar.style.display = 'flex';
    }

    /* ── Validation ── */
    validate(step) {
        this.clearErrors();

        switch (step) {
            case 'interests':
                if (this.profile.interests.length === 0) {
                    this.showError('Please select at least one category.');
                    return false;
                }
                return true;

            case 'age':
                if (!this.profile.dateOfBirth) {
                    this.showError('Please enter your date of birth.');
                    return false;
                }
                return true;

            case 'state':
                if (!this.profile.state) {
                    this.showError('Please select your state.');
                    return false;
                }
                return true;

            case 'education':
                if (!this.profile.education) {
                    this.showError('Please select your education level.');
                    return false;
                }
                return true;

            default:
                return true;
        }
    }

    showError(message) {
        const step = document.querySelector('.step--active');
        if (!step) return;

        let error = step.querySelector('.step__error');
        if (!error) {
            error = document.createElement('div');
            error.className = 'step__error';
            error.setAttribute('role', 'alert');
            error.setAttribute('aria-live', 'assertive');
            step.appendChild(error);
        }
        error.textContent = message;
        error.classList.add('step__error--visible');
    }

    clearErrors() {
        document.querySelectorAll('.step__error').forEach(el => {
            el.classList.remove('step__error--visible');
        });
    }

    /* ── Review ── */
    renderReview() {
        const p = this.profile;

        document.getElementById('review-interests').textContent =
            p.interests.map(i => i === 'exams' ? 'Exams' : i === 'schemes' ? 'Schemes' : 'Business').join(', ') || '—';

        if (p.dateOfBirth) {
            const age = this.calcAge(p.dateOfBirth);
            document.getElementById('review-age').textContent = `${age} years`;
        }

        document.getElementById('review-state').textContent = p.state || '—';
        document.getElementById('review-education').textContent = EDUCATION_LABELS[p.education] || '—';
        document.getElementById('review-category').textContent = CATEGORY_LABELS[p.category] || 'Not specified';
        document.getElementById('review-employment').textContent = EMPLOYMENT_LABELS[p.employmentStatus] || '—';

        if (p.interests.includes('business')) {
            document.getElementById('review-business-group').style.display = 'block';
            document.getElementById('review-business-stage').textContent = BUSINESS_STAGE_LABELS[p.businessStage] || '—';
            document.getElementById('review-business-industries').textContent =
                p.businessIndustries.map(i => INDUSTRY_LABELS[i] || i).join(', ') || '—';
            document.getElementById('review-business-capital').textContent = CAPITAL_LABELS[p.businessCapital] || '—';
        }
    }

    calcAge(dob) {
        const today = new Date();
        const birth = new Date(dob);
        let age = today.getFullYear() - birth.getFullYear();
        const m = today.getMonth() - birth.getMonth();
        if (m < 0 || (m === 0 && today.getDate() < birth.getDate())) age--;
        return age;
    }
}
