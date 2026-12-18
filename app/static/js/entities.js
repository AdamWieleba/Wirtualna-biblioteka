
//  PROSTE TABELE: autorzy, wydawnictwa, gatunki, serie

// jednorazowo buduje formularze dodawania/edycji
function zbudujFormularze() {
  for (const klucz in encje) {
    let html = '<fieldset><legend id="tytul-' + klucz + '">Dodaj</legend>';
    html += '<input type="hidden" id="id-' + klucz + '">';
    for (const pole of encje[klucz].pola) {
      html += pole[1] + ': <input id="pole-' + klucz + '-' + pole[0] + '"> ';
    }
    html += '<br><br><button onclick="zapiszEncje(\'' + klucz + '\')">Zapisz</button> ';
    html += '<button onclick="wyczyscFormularz(\'' + klucz + '\')">Anuluj / wyczyść</button>';
    html += '</fieldset>';
    document.getElementById('formularz-' + klucz).innerHTML = html;
  }
}

function rysujEncje(klucz) {
  const pola = encje[klucz].pola;
  let html = '<table class=\"table table-striped table-hover align-middle\"><tr><th>ID</th>';
  for (const p of pola) html += '<th>' + p[1] + '</th>';
  html += '<th>Akcje</th></tr>';

  for (const rekord of dane[klucz]) {
    html += '<tr><td>' + rekord.id + '</td>';
    for (const p of pola) html += '<td>' + e(rekord[p[0]]) + '</td>';
    html += '<td><button onclick="edytujEncje(\'' + klucz + '\',' + rekord.id + ')">Edytuj</button> ';
    html += '<button onclick="usunEncje(\'' + klucz + '\',' + rekord.id + ')">Usuń</button></td></tr>';
  }
  html += '</table>';
  document.getElementById('lista-' + klucz).innerHTML = html;
}

function edytujEncje(klucz, id) {
  const rekord = dane[klucz].find(r => r.id === id);
  document.getElementById('id-' + klucz).value = id;
  for (const p of encje[klucz].pola) {
    document.getElementById('pole-' + klucz + '-' + p[0]).value = rekord[p[0]];
  }
  document.getElementById('tytul-' + klucz).innerText = 'Edytuj (ID ' + id + ')';
}

function wyczyscFormularz(klucz) {
  document.getElementById('id-' + klucz).value = '';
  for (const p of encje[klucz].pola) {
    document.getElementById('pole-' + klucz + '-' + p[0]).value = '';
  }
  document.getElementById('tytul-' + klucz).innerText = 'Dodaj';
}

async function zapiszEncje(klucz) {
  const cialo = {};
  for (const p of encje[klucz].pola) {
    cialo[p[0]] = wartosc('pole-' + klucz + '-' + p[0]);
  }
  const id = wartosc('id-' + klucz);

  let wynik;
  if (id) wynik = await api('PUT', encje[klucz].adres + '/' + id, cialo);   // edycja
  else    wynik = await api('POST', encje[klucz].adres, cialo);             // dodawanie

  if (wynik) {
    wyczyscFormularz(klucz);
    await odswiezWszystko();
  }
}

async function usunEncje(klucz, id) {
  if (!(await potwierdzUsuniecie('Na pewno usunąć ten rekord?'))) return;
  if (await api('DELETE', encje[klucz].adres + '/' + id)) {
    await odswiezWszystko();
  }
}


