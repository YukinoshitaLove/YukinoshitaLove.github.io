document.querySelectorAll('[data-restoration-viewer]').forEach((viewer) => {
  const inputImage = viewer.querySelector('.restoration-input');
  const resultImage = viewer.querySelector('.restoration-photo');
  const inputLabel = viewer.querySelector('.restoration-label-input');
  const resultLabel = viewer.querySelector('.restoration-label-output');
  const range = viewer.querySelector('.restoration-range');

  function update() {
    const split = Number(range.value);
    viewer.style.setProperty('--split', split + '%');
    range.setAttribute('aria-valuetext', split + '% input visible');
    inputLabel.hidden = split === 0;
    resultLabel.hidden = split === 100;
  }

  function enable() {
    if (!inputImage.naturalWidth || !resultImage.naturalWidth) return;
    inputImage.hidden = false;
    viewer.querySelector('.restoration-divider').hidden = false;
    range.hidden = false;
    update();
  }

  range.addEventListener('input', update);
  inputImage.addEventListener('load', enable, { once: true });
  resultImage.addEventListener('load', enable, { once: true });
  enable();
});
