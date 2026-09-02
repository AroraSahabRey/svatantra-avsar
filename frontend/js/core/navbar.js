/**
 * Navbar — Sticky nav with scroll behavior and mobile menu
 */
export class Navbar {
    constructor() {
        this.navbar = document.querySelector('.navbar');
        this.toggle = document.querySelector('.navbar__toggle');
        this.mobileMenu = document.querySelector('.navbar__mobile');
        this.isOpen = false;
        this.lastScroll = 0;

        if (!this.navbar) return;

        this.init();
    }

    init() {
        window.addEventListener('scroll', () => this.handleScroll(), { passive: true });

        if (this.toggle) {
            this.toggle.addEventListener('click', () => this.toggleMenu());
        }

        // Close menu on link click
        if (this.mobileMenu) {
            this.mobileMenu.querySelectorAll('a').forEach((link) => {
                link.addEventListener('click', () => this.closeMenu());
            });
        }

        // Close on escape
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && this.isOpen) {
                this.closeMenu();
            }
        });
    }

    handleScroll() {
        const scrollY = window.scrollY;

        if (scrollY > 10) {
            this.navbar.classList.add('navbar--scrolled');
        } else {
            this.navbar.classList.remove('navbar--scrolled');
        }

        this.lastScroll = scrollY;
    }

    toggleMenu() {
        this.isOpen ? this.closeMenu() : this.openMenu();
    }

    openMenu() {
        this.isOpen = true;
        this.toggle.classList.add('navbar__toggle--open');
        this.mobileMenu.classList.add('navbar__mobile--open');
        document.body.style.overflow = 'hidden';
        this.toggle.setAttribute('aria-expanded', 'true');
    }

    closeMenu() {
        this.isOpen = false;
        this.toggle.classList.remove('navbar__toggle--open');
        this.mobileMenu.classList.remove('navbar__mobile--open');
        document.body.style.overflow = '';
        this.toggle.setAttribute('aria-expanded', 'false');
    }
}
