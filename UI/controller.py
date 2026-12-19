import copy

import flet as ft
from UI.view import View
from model.model import Model

class Controller:
    def __init__(self, view: View, model: Model):
        self._view = view
        self._model = model
        self._grafo = None

    def handle_create_graph(self, e):
        min_albums = self._view.txtNumAlbumMin.value
        try:
            min_albums = int(min_albums)
        except ValueError:
            self._view.show_alert("Inserire un valore numerico.")
            return

        if min_albums<0:
            self._view.show_alert("Inserire un valore positivo.")
            return

        self._model.load_artists_with_min_albums(min_albums)
        self._grafo = self._model.build_graph()
        n_nodi=self._grafo.number_of_nodes()
        n_archi=self._grafo.number_of_edges()
        self._view.txt_result.controls.append(ft.Text(f"Grafo creato: {n_nodi} nodi (artisti) {n_archi} archi"))
        self._view._page.update()

        artisti = self._model.load_all_artists()
        for nodo in self._grafo.nodes():
            for artista in artisti:
                if artista.id==nodo:
                    self._view.ddArtist.options.append(ft.dropdown.Option(key=str(artista.id),text=artista.name))

        self._view.ddArtist.disabled = False
        self._view.btnArtistsConnected.disabled = False
        self._view.txtMaxArtists.disabled = False
        self._view.txtMinDuration.disabled = False
        self._view.btnSearchArtists.disabled = False
        self._view._page.update()

    def handle_connected_artists(self, e):
        grafo = self._model._graph
        artisti = self._model.load_all_artists()
        self._view.txt_result.clean()
        artista_selezionato = self._view.ddArtist.value
        nome_selezionato = ''
        if artista_selezionato is None:
            self._view.show_alert("Selezionare un artista.")
            return
        artista_selezionato = int(self._view.ddArtist.value)
        vicini = []
        for nodo in grafo.neighbors(artista_selezionato):
            peso = grafo[artista_selezionato][nodo]["weight"]
            vicini.append((nodo,peso))
        for artista in artisti:
            if artista.id==artista_selezionato:
                nome_selezionato = artista.name
        self._view.txt_result.controls.append(ft.Text(f"Artisti direttamente collegati all'artista {artista_selezionato}, {nome_selezionato}"))

        vicini.sort(key=lambda x: x[1])
        for vicino in vicini:
            for artista in artisti:
                if artista.id==vicino[0]:
                    self._view.txt_result.controls.append(ft.Text(f"{artista.id}, {artista.name} - Numero di generi in comune : {vicino[1]}"))

        self._view._page.update()

    def handle_ricerca_artisti(self, e):
        artisti = self._model.load_all_artists()
        artista_selezionato = int(self._view.ddArtist.value)
        nome_selezionato = ''
        lunghezza = self._view.txtMaxArtists.value
        d_min = self._view.txtMinDuration.value
        n_art = self._view.txtMaxArtists.value
        self._view.txt_result.clean()
        try:
            n_art = int(n_art)
        except ValueError:
            self._view.show_alert("Inserire un valore numerico valido.")
            return
        if n_art < 1:
            self._view.show_alert("Inserire un valore positivo.")
            return

        try:
            d_min = float(d_min)
        except ValueError:
            self._view.show_alert("Inserire un valore numerico.")
            return

        if d_min <= 0:
            self._view.show_alert("Inserire un valore positivo.")
            return

        artisti_filtrati = self._model.load_artisti_filtrati(d_min)
        self._nodo_sorgente = int(self._view.ddArtist.value)
        parziale = [self._nodo_sorgente]
        self._percorso_massimo = []
        self._peso_massimo = -1

        self.ricorsione(parziale,artisti_filtrati,n_art)

        #ora mi occupo della stampa
        for artista in artisti:
            if artista.id==artista_selezionato:
                nome_selezionato = artista.name
        self._view.txt_result.controls.append(ft.Text(f"Cammino di peso massimo dall'artista {artista_selezionato}, {nome_selezionato}"))
        self._view.txt_result.controls.append(ft.Text(f"Lunghezza {lunghezza}"))
        for codice in self._percorso_massimo:
            for artista in artisti:
                if codice == artista.id:
                    self._view.txt_result.controls.append(ft.Text(f"{codice}, {artista.name}"))

        self._view.txt_result.controls.append(ft.Text(f"Peso massimo {self._peso_massimo}"))
        self._view._page.update()


    def ricorsione(self,parziale,artisti_filtrati,n_art):
        grafo = self._model._graph
        if len(parziale)==n_art:
            peso = self.calcola_peso_percorso(parziale)
            if peso > self._peso_massimo:
                self._peso_massimo = peso
                self._percorso_massimo = copy.deepcopy(parziale)
            return
        for vicino in grafo.neighbors(parziale[-1]):
            if vicino in artisti_filtrati:
                if vicino not in parziale:
                    parziale.append(vicino)
                    self.ricorsione(parziale, artisti_filtrati, n_art)
                    parziale.pop()

    def calcola_peso_percorso(self, percorso):
        grafo = self._model._graph
        peso_totale = 0
        for i in range(len(percorso)-1):
            u=percorso[i]
            v=percorso[i+1]
            peso_totale += grafo[u][v]['weight']
        return peso_totale





