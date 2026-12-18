
function initCarousels() {

  document.querySelectorAll('[data-gallery-carousel]').forEach(carousel => {
    const gallery = carousel.querySelector('.post-gallery');
    const prev = carousel.querySelector('.gallery-arrow-prev');
    const next = carousel.querySelector('.gallery-arrow-next');

    function update() {
      const maxScroll = gallery.scrollWidth - gallery.clientWidth;
      const scrollable = maxScroll > 2;

      carousel.classList.toggle('is-scrollable', scrollable);
      gallery.classList.toggle('is-centered', !scrollable);

      prev.disabled = gallery.scrollLeft <= 2;
      next.disabled = gallery.scrollLeft >= maxScroll - 2;
    }

    prev.addEventListener('click', () => {
      gallery.scrollBy({
        left: -gallery.clientWidth * 0.8,
        behavior: 'smooth'
      });
    });

    next.addEventListener('click', () => {
      gallery.scrollBy({
        left: gallery.clientWidth * 0.8,
        behavior: 'smooth'
      });
    });

    gallery.addEventListener('scroll', update);
    window.addEventListener('resize', update);

    gallery.querySelectorAll('img').forEach(img => {
      img.addEventListener('load', update);
    });

    update();
  });
} // end of initCarousels()

  // Lightbox
function initLightbox() {
  const lb = document.getElementById('galleryLightbox');
  const lbImg = document.getElementById('galleryLightboxImage');
  const counter = document.getElementById('galleryLightboxCounter');
  const caption = document.getElementById('galleryLightboxCaption');
  const closeBtn = lb?.querySelector('.gallery-lightbox-close');
  const prevBtn = lb?.querySelector('.gallery-lightbox-prev');
  const nextBtn = lb?.querySelector('.gallery-lightbox-next');

  if (!lb || !lbImg || !counter || !closeBtn || !prevBtn || !nextBtn) {
    console.error('Gallery lightbox elements not found');
    return;
  }

function classifyImage(img) {
  if (!img.naturalWidth || !img.naturalHeight) return;

  img.classList.remove('is-landscape', 'is-portrait', 'is-square');

  if (img.naturalWidth > img.naturalHeight) {
    img.classList.add('is-landscape');
  } else if (img.naturalWidth < img.naturalHeight) {
    img.classList.add('is-portrait');
  } else {
    img.classList.add('is-square');
  }
}

document.querySelectorAll('.post-gallery img').forEach(img => {
  if (img.complete) {
    classifyImage(img);
  } else {
    img.addEventListener('load', () => classifyImage(img));
  }
});

  let images = [];
  let current = 0;

  function showImage(index) {
    current = (index + images.length) % images.length;

    lbImg.src = images[current].href;
    caption.textContent = images[current].querySelector('img')?.alt || '';
    caption.hidden = !caption.textContent;
    counter.textContent = `${current + 1} / ${images.length}`;

    prevBtn.hidden = images.length < 2;
    nextBtn.hidden = images.length < 2;
  }

  function openLightbox(link) {
    images = Array.from(
      link.closest('.post-gallery').querySelectorAll('a:has(img)')
    );

    showImage(images.indexOf(link));

    lb.hidden = false;
    document.body.style.overflow = 'hidden';
  }

  function closeLightbox() {
    lb.hidden = true;
    lbImg.src = '';
    document.body.style.overflow = '';
  }

  document.addEventListener('click', event => {
    const link = event.target.closest('.post-gallery a:has(img)');
    if (link) { event.preventDefault(); openLightbox(link); }
  });

  closeBtn.addEventListener('click', closeLightbox);
  prevBtn.addEventListener('click', () => showImage(current - 1));
  nextBtn.addEventListener('click', () => showImage(current + 1));

  lb.addEventListener('click', event => {
    if (event.target === lb) closeLightbox();
  });

  document.addEventListener('keydown', event => {
    if (lb.hidden) return;

    if (event.key === 'Escape') closeLightbox();
    if (event.key === 'ArrowLeft') showImage(current - 1);
    if (event.key === 'ArrowRight') showImage(current + 1);
  });
} // end of initLightbox()

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', function () {
       initLightbox();
       initCarousels();
  });
  document.addEventListener('posts:updated', function () {
       initLightbox();
       initCarousels();
  });
} else {
  initLightbox();
  initCarousels();
}

