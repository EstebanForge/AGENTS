(() => {
  const levels = Array.from(document.querySelectorAll('h1,h2,h3,h4,h5,h6')).slice(0, 40).map((h) => Number(h.tagName[1]));
  const navLinks = Array.from(document.querySelectorAll('nav a[href], [role="navigation"] a[href]'))
    .map((a) => (a.textContent || '').trim()).filter(Boolean).slice(0, 30).sort();
  const help = {
    mailto: document.querySelectorAll('a[href^="mailto:"]').length > 0,
    tel: document.querySelectorAll('a[href^="tel:"]').length > 0,
    contact: Array.from(document.querySelectorAll('a[href]')).some((a) => /contact|help|support/i.test(a.textContent || '') || /contact/i.test(a.getAttribute('href') || '')),
    chat: Array.from(document.querySelectorAll('[id*="chat" i],[class*="chat" i],[id*="intercom" i],[class*="intercom" i],[id*="zendesk" i],[class*="zendesk" i],[class*="tawk" i]')).length > 0,
  };
  return {
    lang: document.documentElement.getAttribute('lang') || '',
    title: (document.title || '').trim(),
    h1: document.querySelectorAll('h1').length,
    landmarks: {
      main: !!document.querySelector('main, [role="main"]'),
      nav: !!document.querySelector('nav, [role="navigation"]'),
      header: !!document.querySelector('body > header, [role="banner"]'),
      footer: !!document.querySelector('body > footer, [role="contentinfo"]'),
    },
    headingLevels: levels,
    navLinks,
    help,
  };
})()
