/**
 * ScrollReveal — IntersectionObserver-based scroll animations
 * Newsio-style reveals with stagger support
 */
export class ScrollReveal {
    constructor(options = {}) {
        this.threshold = options.threshold || 0.1;
        this.rootMargin = options.rootMargin || '0px 0px -40px 0px';
        this.selector = options.selector || '.reveal, .reveal-fade, .reveal-left, .reveal-right, .reveal-scale, .reveal-rotate, .reveal-blur, .reveal-text, .reveal-light, .stagger';

        this.prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

        if (this.prefersReducedMotion) {
            this.revealAll();
            return;
        }

        this.observer = new IntersectionObserver(
            (entries) => this.handleIntersection(entries),
            { threshold: this.threshold, rootMargin: this.rootMargin }
        );

        this.init();
    }

    init() {
        document.querySelectorAll(this.selector).forEach((el) => {
            this.observer.observe(el);
        });
    }

    handleIntersection(entries) {
        entries.forEach((entry) => {
            if (entry.isIntersecting) {
                const el = entry.target;
                el.classList.add('visible');
                this.observer.unobserve(el);
            }
        });
    }

    revealAll() {
        document.querySelectorAll(this.selector).forEach((el) => {
            el.classList.add('visible');
        });
    }

    destroy() {
        if (this.observer) {
            this.observer.disconnect();
        }
    }
}

/**
 * HeroEntrance — Word-by-word blur + translateY animation
 */
export class HeroEntrance {
    constructor(element) {
        if (!element) return;
        this.element = element;
        this.prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

        if (this.prefersReducedMotion) {
            element.querySelectorAll('.hero-word').forEach(w => w.classList.add('visible'));
            return;
        }

        this.tokenize();
        this.animate();
    }

    tokenize() {
        const text = this.element.textContent;
        const words = text.split(/\s+/);
        this.element.innerHTML = words.map(word => `<span class="hero-word">${word}</span>`).join(' ');
    }

    animate() {
        const words = this.element.querySelectorAll('.hero-word');
        words.forEach((word, i) => {
            setTimeout(() => {
                word.classList.add('visible');
            }, i * 80);
        });
    }
}
