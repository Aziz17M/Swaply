function scrollToSection(id) {
  const el = document.getElementById(id);
  if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

const counters = [
  { id: 'counter-users',  end: 500,  suffix: '+',  decimals: 0 },
  { id: 'counter-swaps',  end: 1.2,  suffix: 'k+', decimals: 1 },
  { id: 'counter-skills', end: 150,  suffix: '+',  decimals: 0 },
];

function animateCounter(el, end, suffix, decimals, duration = 2000) {
  const startTime = performance.now();
  function step(now) {
    const progress = Math.min((now - startTime) / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    const current = end * eased;
    el.textContent = (decimals === 1 ? current.toFixed(1) : Math.floor(current)) + suffix;
    if (progress < 1) requestAnimationFrame(step);
    else el.textContent = (decimals === 1 ? end.toFixed(1) : end) + suffix;
  }
  requestAnimationFrame(step);
}

window.addEventListener('scroll', () => {
  const nav = document.querySelector('.navbar');
  if (nav) nav.style.boxShadow = window.scrollY > 10 ? '0 1px 8px rgba(0,0,0,.08)' : 'none';
}, { passive: true });

document.addEventListener('DOMContentLoaded', () => {
  setTimeout(() => {
    counters.forEach(c => {
      const el = document.getElementById(c.id);
      if (el) animateCounter(el, c.end, c.suffix, c.decimals);
    });
  }, 300);
});
