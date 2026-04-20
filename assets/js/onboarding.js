// First-visit onboarding modal + persistent "?" help button to re-open it.
(function () {
  const KEY = (window.MMConfig && window.MMConfig.onboardingKey) || 'miramonkeys-onboarded';
  const backdrop = document.getElementById('mm-onboarding-backdrop');
  const closeBtn = document.getElementById('mm-onboarding-close');
  const helpBtn  = document.getElementById('mm-help-btn');

  if (!backdrop || !closeBtn || !helpBtn) return;

  const show = () => { backdrop.style.display = 'flex'; };
  const hide = () => {
    backdrop.style.display = 'none';
    try { localStorage.setItem(KEY, '1'); } catch (e) { /* ignore */ }
  };

  try {
    if (!localStorage.getItem(KEY)) show();
  } catch (e) {
    show();
  }

  closeBtn.addEventListener('click', hide);
  backdrop.addEventListener('click', (e) => { if (e.target === backdrop) hide(); });
  helpBtn.addEventListener('click', show);
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && backdrop.style.display === 'flex') hide();
  });
})();
