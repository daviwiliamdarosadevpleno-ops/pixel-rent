/* Pixel Rent: destaca no menu lateral o item da tela aberta (usado pelo pixelrent.css). */
// Destaca no menu lateral o item da tela aberta: compara o título da barra do topo
// (o mesmo texto que o layout recebe em shell(titulo, ...)) com o texto de cada item do menu.
(function () {
  var titulo = document.querySelector('.page-wrapper > .navbar .navbar-text');
  if (!titulo) return;
  var alvo = titulo.textContent.trim();
  document.querySelectorAll('.navbar-vertical .nav-link').forEach(function (link) {
    if (link.textContent.trim() === alvo) {
      link.classList.add('pr-atual');
      link.setAttribute('aria-current', 'page');
    }
  });
})();
