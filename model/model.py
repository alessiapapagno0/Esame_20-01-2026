from typing import cast

import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        self._graph = nx.Graph()
        self._artists_list = []
        self.load_all_artists()
        self._artisti_filtrati = []

    def load_all_artists(self):
        self._artists_list = DAO.get_all_artists()
        print(f"Artisti: {self._artists_list}")
        return self._artists_list

    def load_artists_with_min_albums(self, min_albums):
        #lista di oggetti artista
        self._artists_list = DAO().get_nodi_from_db(min_albums)

    def build_graph(self):
        for artista in self._artists_list:
            self._graph.add_node(artista.id)
        for collegamento in DAO().get_archi_from_db():
            if self._graph.has_node(collegamento.id1) and self._graph.has_node(collegamento.id2):
                self._graph.add_edge(collegamento.id1, collegamento.id2,weight=collegamento.peso)
        return self._graph

    def load_artisti_filtrati(self,d_min):
        self._artisti_filtrati = DAO().artisti_filtrati_from_db(d_min)
        return self._artisti_filtrati

