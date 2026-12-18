
//  START: pobranie wszystkiego i odświeżenie widoku

async function odswiezWszystko() {
  for (const klucz in encje) {
    const wynik = await api('GET', encje[klucz].adres);
    if (wynik) dane[klucz] = wynik;
    rysujEncje(klucz);
  }

  // listy rozwijane
  const autor = a => a.first_name + ' ' + a.last_name;
  const nazwa = x => x.name;
  wypelnijSelect('filtr-autor', dane.authors, autor, '— wszyscy —');
  wypelnijSelect('filtr-gatunek', dane.categories, nazwa, '— wszystkie —');
  wypelnijSelect('ksiazka-wydawnictwo', dane.publishers, p => p.name + ' (' + p.city + ')');
  wypelnijSelect('ksiazka-gatunek', dane.categories, nazwa);
  wypelnijSelect('ksiazka-seria', dane.series, nazwa, '— brak —');
  wypelnijSelect('wybor-serii', dane.series, nazwa, '— wybierz serię —');
  rysujAutorowWFormularzu();

  await wczytajKsiazki();
  await wczytajTomy();
}

// Ponowne stylowanie po wygenerowaniu elementów HTML.
const pierwotneOdswiezWszystko = odswiezWszystko;
odswiezWszystko = async function() {
  await pierwotneOdswiezWszystko();
  zastosujStyleBootstrap(document);
};

// Inicjalizacja po zdefiniowaniu wszystkich funkcji.
zbudujFormularze();
pokazSekcje('ksiazki');
odswiezWszystko();
