
//  DANE I USTAWIENIA

// tu trzymamy to, co przyszło z serwera
const dane = { books: [], authors: [], publishers: [], categories: [], series: [] };

// Opis prostych tabel (autorzy, wydawnictwa, gatunki, serie).
// Każda ma adres w API i listę pól: [nazwa_pola_w_API, napis_w_formularzu]
const encje = {
  authors:    { adres: '/api/authors',    pola: [['first_name', 'Imię'], ['last_name', 'Nazwisko']] },
  publishers: { adres: '/api/publishers', pola: [['name', 'Nazwa'], ['city', 'Miasto']] },
  categories: { adres: '/api/categories', pola: [['name', 'Nazwa gatunku']] },
  series:     { adres: '/api/series',     pola: [['name', 'Nazwa serii']] },
};


//  FUNKCJE POMOCNICZE

// zabezpiecza tekst przed wstawieniem do HTML-a (np. tytuł z znakiem <)
function e(tekst) {
  if (tekst === null || tekst === undefined) return '';
  return String(tekst).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function wartosc(id) {
  return document.getElementById(id).value.trim();
}

// wysyła zapytanie do backendu; zwraca dane albo null, gdy był błąd
async function api(metoda, adres, cialo) {
  const opcje = { method: metoda, headers: { 'Content-Type': 'application/json' } };
  if (cialo !== undefined) opcje.body = JSON.stringify(cialo);

  const odpowiedz = await fetch(adres, opcje);
  if (odpowiedz.status === 204) return true;   // np. udane usunięcie

  const json = await odpowiedz.json();
  if (!odpowiedz.ok) {
    let tekst = 'Błąd: ' + (json.error || odpowiedz.status);
    if (json.details) {
      for (const pole in json.details) tekst += '\n - ' + pole + ': ' + json.details[pole];
    }
    if (odpowiedz.status === 409) tekst += '\n(Ten rekord jest gdzieś używany, więc nie można go usunąć.)';
    if (window.Swal) Swal.fire({ icon: 'error', title: 'Nie udało się wykonać operacji', text: tekst, confirmButtonText: 'OK' });
    else alert(tekst);
    return null;
  }
  return json;
}

function nazwiskaAutorow(ksiazka) {
  if (ksiazka.authors.length === 0) return '(brak autora)';
  return ksiazka.authors.map(a => e(a.first_name + ' ' + a.last_name)).join(', ');
}

function opisSerii(ksiazka) {
  if (!ksiazka.series) return '';
  return e(ksiazka.series) + (ksiazka.series_number ? ' (tom ' + ksiazka.series_number + ')' : '');
}

// wypełnia <select> opcjami, zachowując to, co było wybrane
function wypelnijSelect(idSelecta, lista, funkcjaNapisu, napisPustej) {
  const select = document.getElementById(idSelecta);
  const poprzednia = select.value;
  let html = '';
  if (napisPustej !== undefined) html += '<option value="">' + napisPustej + '</option>';
  for (const el of lista) {
    html += '<option value="' + el.id + '">' + e(funkcjaNapisu(el)) + '</option>';
  }
  select.innerHTML = html;
  // przywracamy poprzedni wybór tylko jeśli taka opcja nadal istnieje,
  // w przeciwnym razie zostaje zaznaczona pierwsza opcja z listy
  if (poprzednia && select.querySelector('option[value="' + poprzednia + '"]')) {
    select.value = poprzednia;
  }
}




// Wspólne potwierdzenie usuwania (SweetAlert2).
async function potwierdzUsuniecie(tekst) {
  if (!window.Swal) return window.confirm(tekst);
  const wynik = await Swal.fire({
    title: 'Czy na pewno?', text: tekst, icon: 'warning',
    showCancelButton: true, confirmButtonText: 'Usuń', cancelButtonText: 'Anuluj',
    confirmButtonColor: '#c44545', reverseButtons: true
  });
  return wynik.isConfirmed;
}

// Dodaje klasy Bootstrapa także do pól i przycisków generowanych dynamicznie.
function zastosujStyleBootstrap(korzen = document) {
  korzen.querySelectorAll('input:not([type=hidden])').forEach(el => {
    if (el.type === 'checkbox') el.classList.add('form-check-input');
    else el.classList.add('form-control', 'form-control-sm');
  });
  korzen.querySelectorAll('select').forEach(el => el.classList.add('form-select', 'form-select-sm'));
  korzen.querySelectorAll('button').forEach(el => {
    if (el.classList.contains('nav-link')) return;
    if (!el.classList.contains('btn')) el.classList.add('btn', 'btn-sm', 'btn-outline-primary');
  });
  korzen.querySelectorAll('table').forEach(el => el.classList.add('table', 'table-striped', 'table-hover', 'align-middle'));
}

//  MENU

function pokazSekcje(nazwa, przycisk) {
  for (const s of document.querySelectorAll('.sekcja')) s.style.display = 'none';
  document.getElementById('sekcja-' + nazwa).style.display = 'block';
  document.querySelectorAll('.app-nav .nav-link').forEach(el => el.classList.remove('active'));
  if (przycisk) przycisk.classList.add('active');
  else { const map = {ksiazki:0, series:1, authors:2, publishers:3, categories:4}; document.querySelectorAll('.app-nav .nav-link')[map[nazwa]]?.classList.add('active'); }
}


