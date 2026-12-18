
//  KSIĄŻKI

async function wczytajKsiazki() {
  // zbieramy tylko niepuste pola wyszukiwania
  const parametry = new URLSearchParams();
  const mapa = {
    title: 'szukaj-tytul', author: 'szukaj-autor', publisher: 'szukaj-wydawnictwo',
    category_id: 'filtr-gatunek', author_id: 'filtr-autor',
    sort_by: 'sortuj-wg', order: 'kierunek',
  };
  for (const nazwa in mapa) {
    const v = wartosc(mapa[nazwa]);
    if (v) parametry.append(nazwa, v);
  }

  const wynik = await api('GET', '/api/books?' + parametry.toString());
  if (wynik) {
    dane.books = wynik;
    rysujKsiazki();
  }
}

function rysujKsiazki() {
  let html = '<table class=\"table table-striped table-hover align-middle\"><tr><th>Tytuł</th><th>Autorzy</th><th>Rok</th><th>Wydawnictwo</th><th>Gatunek</th><th>Seria</th><th>Akcje</th></tr>';

  for (const k of dane.books) {
    html += '<tr>';
    html += '<td>' + e(k.title) + '</td>';
    html += '<td>' + nazwiskaAutorow(k) + '</td>';
    html += '<td>' + k.publication_year + '</td>';
    html += '<td>' + e(k.publisher) + '</td>';
    html += '<td>' + e(k.category) + '</td>';
    html += '<td>' + opisSerii(k) + '</td>';
    html += '<td><button onclick="pokazSzczegoly(' + k.id + ')">Szczegóły</button> ';
    html += '<button onclick="edytujKsiazke(' + k.id + ')">Edytuj</button> ';
    html += '<button onclick="usunKsiazke(' + k.id + ')">Usuń</button></td>';
    html += '</tr>';
  }
  html += '</table>';
  if (dane.books.length === 0) html += '<p>Brak książek spełniających kryteria.</p>';
  document.getElementById('lista-ksiazki').innerHTML = html;
}

function wyczyscFiltry() {
  for (const id of ['szukaj-tytul', 'szukaj-autor', 'szukaj-wydawnictwo', 'filtr-gatunek', 'filtr-autor']) {
    document.getElementById(id).value = '';
  }
  document.getElementById('sortuj-wg').value = 'id';
  document.getElementById('kierunek').value = 'asc';
  wczytajKsiazki();
}

async function pokazSzczegoly(id) {
  const div = document.getElementById('szczegoly');
  div.style.display = 'none';

  const k = await api('GET', '/api/books/' + id);
  if (!k) return;
  div.innerHTML =
    '<h3>' + e(k.title) + '</h3>' +
    '<p><b>Autorzy:</b> ' + nazwiskaAutorow(k) + '</p>' +
    '<p><b>Rok wydania:</b> ' + k.publication_year + '</p>' +
    '<p><b>Wydawnictwo:</b> ' + e(k.publisher) + '</p>' +
    '<p><b>Gatunek:</b> ' + e(k.category) + '</p>' +
    '<p><b>Seria:</b> ' + (k.series ? opisSerii(k) : '(brak)') + '</p>' +
    '<button onclick="document.getElementById(\'szczegoly\').style.display=\'none\'">Zamknij</button>';
  div.style.display = 'block';
}

function edytujKsiazke(id) {
  const k = dane.books.find(b => b.id === id);
  document.getElementById('ksiazka-id').value = id;
  document.getElementById('ksiazka-tytul').value = k.title;
  document.getElementById('ksiazka-rok').value = k.publication_year;
  document.getElementById('ksiazka-wydawnictwo').value = k.publisher_id;
  document.getElementById('ksiazka-gatunek').value = k.category_id;
  document.getElementById('ksiazka-seria').value = k.series_id === null ? '' : k.series_id;
  document.getElementById('ksiazka-numer').value = k.series_number === null ? '' : k.series_number;
  zaznaczAutorow(k.authors.map(a => a.id));
  document.getElementById('tytul-formularza-ksiazki').innerText = 'Edytuj książkę (ID ' + id + ')';
}

// lista pól wyboru z autorami w formularzu książki (zachowuje to, co już zaznaczono)
function rysujAutorowWFormularzu() {
  const zaznaczeni = zaznaczeniAutorzy();
  let html = '';
  for (const a of dane.authors) {
    const zaznaczony = zaznaczeni.includes(a.id) ? ' checked' : '';
    html += '<label><input type="checkbox" value="' + a.id + '"' + zaznaczony + '> ' +
            e(a.first_name + ' ' + a.last_name) + '</label><br>';
  }
  if (html === '') html = '(brak autorów – dodaj ich w zakładce Autorzy)';
  document.getElementById('ksiazka-autorzy').innerHTML = html;
}

// zwraca numery ID zaznaczonych autorów, np. [1, 4]
function zaznaczeniAutorzy() {
  const pola = document.querySelectorAll('#ksiazka-autorzy input:checked');
  return Array.from(pola).map(pole => Number(pole.value));
}

// zaznacza tylko autorów z podanej listy ID
function zaznaczAutorow(listaId) {
  for (const pole of document.querySelectorAll('#ksiazka-autorzy input')) {
    pole.checked = listaId.includes(Number(pole.value));
  }
}

function wyczyscFormularzKsiazki() {
  for (const id of ['ksiazka-id', 'ksiazka-tytul', 'ksiazka-rok', 'ksiazka-numer', 'ksiazka-seria']) {
    document.getElementById(id).value = '';
  }
  document.getElementById('ksiazka-wydawnictwo').selectedIndex = 0;
  document.getElementById('ksiazka-gatunek').selectedIndex = 0;
  zaznaczAutorow([]);
  document.getElementById('tytul-formularza-ksiazki').innerText = 'Dodaj książkę';
}

async function zapiszKsiazke() {
  const id = wartosc('ksiazka-id');
  const seria = wartosc('ksiazka-seria');
  const numer = wartosc('ksiazka-numer');

  if (!wartosc('ksiazka-rok')) { alert('Podaj rok wydania'); return; }
  if (!wartosc('ksiazka-wydawnictwo') || !wartosc('ksiazka-gatunek')) {
    alert('Najpierw dodaj wydawnictwo i gatunek (zakładki u góry), potem je wybierz.');
    return;
  }

  const cialo = {
    title: wartosc('ksiazka-tytul'),
    publication_year: Number(wartosc('ksiazka-rok')),
    publisher_id: Number(wartosc('ksiazka-wydawnictwo')),
    category_id: Number(wartosc('ksiazka-gatunek')),
    series_id: seria ? Number(seria) : null,
    series_number: (seria && numer) ? Number(numer) : null,
    author_ids: zaznaczeniAutorzy(),   // przy edycji zastępuje dotychczasową listę autorów
  };

  let wynik;
  if (id) wynik = await api('PUT', '/api/books/' + id, cialo);
  else    wynik = await api('POST', '/api/books', cialo);

  if (wynik) {
    wyczyscFormularzKsiazki();
    await wczytajKsiazki();
    await wczytajTomy();
  }
}

async function usunKsiazke(id) {
  if (!(await potwierdzUsuniecie('Na pewno usunąć tę książkę?'))) return;
  if (await api('DELETE', '/api/books/' + id)) {
    await wczytajKsiazki();
    await wczytajTomy();
  }
}


