/**
 * Hero — Entrance animations and scroll interaction
 */
export function initHero() {
    const hero = document.querySelector('.hero');
    if (!hero) return;

    const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (prefersReducedMotion) return;

    // Staggered entrance for hero content
    const elements = hero.querySelectorAll('.reveal, .reveal-scale');
    elements.forEach((el, i) => {
        el.style.opacity = '0';
        el.style.transform = el.classList.contains('reveal-scale')
            ? 'scale(0.95) translateY(20px)'
            : 'translateY(30px)';
        el.style.transition = `opacity 600ms ${i * 100}ms cubic-bezier(0, 0, 0.2, 1), transform 600ms ${i * 100}ms cubic-bezier(0, 0, 0.2, 1)`;

        requestAnimationFrame(() => {
            requestAnimationFrame(() => {
                el.style.opacity = '1';
                el.style.transform = el.classList.contains('reveal-scale')
                    ? 'scale(1) translateY(0)'
                    : 'translateY(0)';
            });
        });
    });

    // Parallax on scroll (subtle)
    let ticking = false;
    window.addEventListener('scroll', () => {
        if (!ticking) {
            requestAnimationFrame(() => {
                const scrollY = window.scrollY;
                const heroHeight = hero.offsetHeight;

                if (scrollY < heroHeight) {
                    const progress = scrollY / heroHeight;
                    const content = hero.querySelector('.hero__content');
                    const visual = hero.querySelector('.hero__visual');

                    if (content) {
                        content.style.transform = `translateY(${scrollY * 0.15}px)`;
                        content.style.opacity = 1 - progress * 0.6;
                    }
                    if (visual) {
                        visual.style.transform = `translateY(${scrollY * 0.08}px)`;
                    }
                }

                ticking = false;
            });
            ticking = true;
        }
    }, { passive: true });
}
