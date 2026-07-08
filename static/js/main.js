// main.js — students will add JavaScript here as features are built

(function () {
    var trigger = document.getElementById('how-it-works-trigger');
    var overlay = document.getElementById('demo-modal');
    var closeBtn = document.getElementById('demo-modal-close');
    var iframe = document.getElementById('demo-modal-iframe');

    if (!trigger || !overlay || !closeBtn || !iframe) return;

    var videoUrl = iframe.getAttribute('data-src');

    function openModal(event) {
        event.preventDefault();
        iframe.src = videoUrl + '?autoplay=1&rel=0';
        overlay.classList.add('is-open');
        document.body.classList.add('modal-open');
    }

    function closeModal() {
        overlay.classList.remove('is-open');
        document.body.classList.remove('modal-open');
        iframe.src = '';
    }

    trigger.addEventListener('click', openModal);
    closeBtn.addEventListener('click', closeModal);

    overlay.addEventListener('click', function (event) {
        if (event.target === overlay) closeModal();
    });

    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape' && overlay.classList.contains('is-open')) closeModal();
    });
})();
