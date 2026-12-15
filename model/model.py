import networkx as nx

from database.dao import DAO


class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self.G = nx.Graph()
        self.dizionario_magazzini = {}
        self.lista_magazzini = []
        self.lista_rotte = []


    def get_magazzini(self):

        if len(self.lista_magazzini) == 0:
            self.lista_magazzini = DAO.read_all_magazzini()

        for magazzino in self.lista_magazzini:
            self.dizionario_magazzini[magazzino.id] = magazzino

        return self.lista_magazzini


    def get_rotte(self):

        if len(self.lista_rotte) == 0:
            self.lista_rotte = DAO.read_all_rotte(self.dizionario_magazzini)

        return self.lista_rotte

    def calcolo_fattore_strada(self,rotta):

        if rotta.tipo_strada == "autostrada":
            return 1.0
        elif rotta.tipo_strada == "statale":
            return 1.5
        elif rotta.tipo_strada == "sterrata":
            return 2.0

        return 1.0





    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        # TODO

        self.G.clear()
        if len(self.lista_rotte) == 0:
            self.get_magazzini()
            self.get_rotte()

        for rotta in self.lista_rotte:
            if rotta.anno <= year:
                u = rotta.magazzino1
                v = rotta.magazzino2
                peso = float(rotta.distanza) * self.calcolo_fattore_strada(rotta)

                if not self.G.has_edge(u, v) or peso < self.G[u][v]["weight"]:
                    self.G.add_edge(u, v, weight = peso)

        return self.G

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO

        self.archi = self.G.edges.data("weight")
        arc_min = min(self.archi, key = lambda x:x[2])
        arc_max = max(self.archi, key = lambda x:x[2])

        return arc_min[2], arc_max[2]



    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO

        count_minori = 0
        count_maggiori = 0

        for arco in self.archi:
            if arco[2] > soglia:
                count_maggiori += 1
            elif arco[2] < soglia:
                count_minori += 1

        return count_minori, count_maggiori


    """Implementare la parte di ricerca del cammino minimo"""
    # TODO


    def calcolo_cammino_minimo(self,soglia):

        self.soluzione_migliore = []
        self.peso_migliore = float("inf")

        sub_g = nx.Graph()
        for u,v,data in self.G.edges(data=True):
            if data["weight"] > soglia:
                sub_g.add_edge(u, v, weight = data["weight"])


        nodi = list(sub_g.nodes())
        for i in range(len(nodi)):
            for j in range(i+1,len(nodi)):
                source = nodi[i]
                target = nodi[j]

                if nx.has_path(sub_g, source, target):
                    for path in nx.shortest_simple_paths(sub_g, source, target, weight="weight"):

                        if len(path) >= 3:
                            peso = nx.path_weight(sub_g,path,weight="weight")

                            if peso < self.peso_migliore:
                                self.peso_migliore = peso
                                self.soluzione_migliore = path

                            break #Il prim cammino con len(path) >= 3 è già il minimo per questa coppia


        return self.soluzione_migliore




    def cammino_minimo_con_ricorisone(self,soglia):

        self.soluzione_migliore = []
        self.peso_migliore = float("inf")


        for nodo in self.G.nodes():
            parziale = [nodo]

            self.ricorsione(parziale,soglia)

        return self.soluzione_migliore


    def ricorsione(self,parziale,soglia):

        peso_attuale = self.calcola_peso(parziale)
        if peso_attuale >= self.peso_migliore:
            return


        if len(parziale) >= 3:
            self.peso_migliore = peso_attuale
            self.soluzione_migliore = parziale.copy()
            return

        ultimo = parziale[-1]
        for vicino in self.G.neighbors(ultimo):
            peso_arco = self.G[ultimo][vicino]["weight"]

            if peso_arco > soglia and vicino not in parziale:

                parziale.append(vicino)
                self.ricorsione(parziale,soglia)
                parziale.pop()


    def calcola_peso(self, cammino):
        peso = 0

        for i in range(len(cammino)-1):
            luogo1 = cammino[i]
            luogo2 = cammino[i+1]

            peso += self.G[luogo1][luogo2]["weight"]

        return peso



