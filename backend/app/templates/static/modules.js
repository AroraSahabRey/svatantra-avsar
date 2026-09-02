/**
 * ScrollReveal — IntersectionObserver with stagger, parallax, and reveal types
 */
export class ScrollReveal {
    constructor(options = {}) {
        this.threshold = options.threshold || 0.1;
        this.rootMargin = options.rootMargin || '0px 0px -60px 0px';
        this.selector = options.selector || '[class*="reveal-"], .stagger, .parallax-element, .reveal-divider';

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
 * HeroEntrance — Word-by-word blur + scale + translateY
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
            }, i * 100);
        });
    }
}

/**
 * ParallaxScroll — Smooth parallax on scroll (GPU-only transforms)
 */
export class ParallaxScroll {
    constructor(options = {}) {
        this.selector = options.selector || '.parallax-element';
        this.speed = options.speed || 0.15;
        this.prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

        if (this.prefersReducedMotion) return;

        this.elements = document.querySelectorAll(this.selector);
        if (this.elements.length === 0) return;

        this.ticking = false;
        this.lastScroll = 0;

        window.addEventListener('scroll', () => this.onScroll(), { passive: true });
    }

    onScroll() {
        this.lastScroll = window.scrollY;
        if (!this.ticking) {
            requestAnimationFrame(() => {
                this.update();
                this.ticking = false;
            });
            this.ticking = true;
        }
    }

    update() {
        const viewportHeight = window.innerHeight;
        this.elements.forEach(el => {
            const rect = el.getBoundingClientRect();
            const elementCenter = rect.top + rect.height / 2;
            const viewportCenter = viewportHeight / 2;
            const distance = elementCenter - viewportCenter;
            const offset = distance * this.speed;
            el.style.transform = `translateY(${offset}px)`;
        });
    }
}

/**
 * SmoothCounter — Animate numbers counting up
 */
export class SmoothCounter {
    constructor(element, target, duration = 1500) {
        this.element = element;
        this.target = target;
        this.duration = duration;
        this.start = 0;
        this.startTime = null;

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    this.animate();
                    observer.unobserve(element);
                }
            });
        }, { threshold: 0.5 });

        observer.observe(element);
    }

    animate() {
        this.startTime = performance.now();
        const step = (timestamp) => {
            const progress = Math.min((timestamp - this.startTime) / this.duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);
            const current = Math.round(this.start + (this.target - this.start) * eased);
            this.element.textContent = current.toLocaleString();
            if (progress < 1) requestAnimationFrame(step);
        };
        requestAnimationFrame(step);
    }
}
