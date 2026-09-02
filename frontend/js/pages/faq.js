/**
 * FAQ — Accessible accordion using <details> elements
 * Enhances with smooth height transitions
 */
export function initFAQ() {
    const items = document.querySelectorAll('.faq__item');

    items.forEach((item) => {
        const summary = item.querySelector('.faq__question');
        const answer = item.querySelector('.faq__answer');

        if (!summary || !answer) return;

        // Set initial max-height for transition
        item.addEventListener('toggle', () => {
            if (item.open) {
                answer.style.maxHeight = answer.scrollHeight + 'px';
                answer.style.opacity = '1';
            } else {
                answer.style.maxHeight = '0';
                answer.style.opacity = '0';
            }
        });

        // Initial state
        answer.style.maxHeight = '0';
        answer.style.opacity = '0';
        answer.style.overflow = 'hidden';
        answer.style.transition = 'max-height 300ms ease, opacity 200ms ease';

        // If already open (e.g. page reload), set height
        if (item.open) {
            answer.style.maxHeight = answer.scrollHeight + 'px';
            answer.style.opacity = '1';
        }
    });
}
