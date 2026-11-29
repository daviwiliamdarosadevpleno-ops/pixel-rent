// Pixel Rent: destaca no menu lateral o item da tela aberta.
// Compara o título da barra do topo (o mesmo texto que o layout recebe em shell(titulo, ...))
// com o texto de cada item do menu. O visual do destaque está em css/pixelrent.css (.pr-atual).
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
