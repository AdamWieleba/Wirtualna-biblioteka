
//  KSIĄŻKI WG SERII

async function wczytajTomy() {
  const idSerii = wartosc('wybor-serii');
  const miejsce = document.getElementById('lista-tomow');
  if (!idSerii) { miejsce.innerHTML = ''; return; }

  const ksiazki = await api('GET', '/api/series/' + idSerii + '/books');
  if (!ksiazki) return;

  let html = '<table class=\"table table-striped table-hover align-middle\"><tr><th>Tom</th><th>Tytuł</th><th>Autorzy</th><th>Rok</th></tr>';
  for (const k of ksiazki) {
    html += '<tr><td>' + (k.series_number || '?') + '</td><td>' + e(k.title) + '</td><td>' +
            nazwiskaAutorow(k) + '</td><td>' + k.publication_year + '</td></tr>';
  }
  html += '</table>';
  if (ksiazki.length === 0) html = '<p>Ta seria nie ma jeszcze książek.</p>';
  miejsce.innerHTML = html;
}


