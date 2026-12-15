import networkx as nx
from database.dao import DAO
class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self.G = nx.Graph()
        self.fattori_strada = {
            'autostrada': 1,
            'statale': 1.5,
            'sterrata': 2
        }

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        archi = DAO.get_archi(year)
        nodi = DAO.get_nodi(year)
        for n in nodi:
            id_magazzino = n.id
            self.G.add_node(id_magazzino, nome=n.nome, citta=n.citta)
        for a in archi:
            peso = float(a.distanza) * self.fattori_strada[a.tipo_strada]
            id_magazzino1 = a.id_magazzino1
            id_magazzino2 = a.id_magazzino2
            self.G.add_edge(id_magazzino1, id_magazzino2, weight=peso)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO
        lista_vuota = []
        for e in self.G.edges(data=True):
            lista_vuota.append(e[2]['weight'])
        return min(lista_vuota), max(lista_vuota)
    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO
        minori = 0
        maggiori = 0
        for e in self.G.edges(data=True):
            peso = e[2]['weight']

            if peso < soglia:
                minori += 1
            elif peso > soglia:
                maggiori += 1
        return minori, maggiori
    """Implementare la parte di ricerca del cammino minimo"""
    # TODO
    def get_cammino_minimo_networkx(self, soglia):
        G_filtrato = nx.Graph()

        for u, v, dati in self.G.edges(data=True):
            if dati['weight'] > soglia:
                G_filtrato.add_edge(u, v, weight=dati['weight'])
        cammino_migliore = []

        # Inizializzo il peso minimo a infinito,
        # così qualsiasi percorso valido avrà inizialmente un peso inferiore
        peso_minimo = float('inf')

        # Creo una lista contenente tutti i nodi del grafo filtrato
        nodi = list(G_filtrato.nodes())

        # Scorro tutti gli indici della lista dei nodi
        for i in range(len(nodi)):

            # Scorro gli indici successivi a i,
            # evitando di confrontare un nodo con sé stesso
            # e di ripetere le coppie già considerate
            for j in range(i + 1, len(nodi)):

                try:
                    # Genero i percorsi semplici tra i due nodi,
                    # ordinati dal peso totale minore al maggiore
                    percorsi = nx.shortest_simple_paths(
                        G_filtrato, nodi[i], nodi[j], weight='weight'
                    )

                    # Esamino i percorsi generati
                    for cammino in percorsi:

                        # Controllo che il percorso contenga almeno 3 nodi,
                        # quindi almeno 2 archi
                        if len(cammino) >= 3:

                            # Inizializzo a zero il peso totale del percorso
                            peso_totale = 0

                            # Scorro gli archi che compongono il percorso
                            for k in range(len(cammino) - 1):
                                # Recupero il peso dell'arco tra due nodi consecutivi
                                # e lo aggiungo al peso totale
                                peso_totale += G_filtrato[cammino[k]][cammino[k + 1]]['weight']

                            # Controllo se il peso del percorso è inferiore
                            # al peso del miglior percorso trovato finora
                            if peso_totale < peso_minimo:
                                # Aggiorno il peso minimo
                                peso_minimo = peso_totale

                                # Salvo il nuovo cammino migliore
                                cammino_migliore = cammino

                            # Interrompo il ciclo dei percorsi:
                            # il primo percorso valido è il più leggero
                            # tra quelli generati per questa coppia
                            break

                # Se i due nodi non sono collegati, passo alla coppia successiva
                except nx.NetworkXNoPath:
                    continue

        # Restituisco la sequenza ordinata degli ID dei magazzini
        # Se non esistono percorsi validi, restituisco una lista vuota
        return cammino_migliore
    def get_cammino_minimo_ricorsivo(self, soglia):

        # Inizializzo il miglior cammino trovato
        cammino_migliore = []

        # Inizializzo il peso minimo a infinito
        peso_minimo = float('inf')

        # Funzione ricorsiva che esplora i percorsi a partire da un nodo
        def ricerca(cammino, peso_totale):

            # Accedo alle variabili definite nella funzione esterna
            nonlocal cammino_migliore, peso_minimo

            # Se il percorso contiene almeno 3 nodi,
            # significa che è composto da almeno 2 archi
            if len(cammino) >= 3:

                # Controllo se il peso totale è inferiore al minimo trovato
                if peso_totale < peso_minimo:

                    # Aggiorno il peso minimo
                    peso_minimo = peso_totale

                    # Salvo una copia del percorso migliore
                    cammino_migliore = cammino.copy()

            # Recupero l'ultimo nodo del percorso attuale
            ultimo_nodo = cammino[-1]

            # Esamino tutti i nodi collegati all'ultimo nodo
            for vicino in self.G.neighbors(ultimo_nodo):

                # Recupero il peso dell'arco tra i due nodi
                peso = self.G[ultimo_nodo][vicino]['weight']

                # Verifico che il peso sia maggiore della soglia
                # e che il nodo non sia già presente nel percorso
                if peso > soglia and vicino not in cammino:

                    # Aggiungo il nuovo nodo al percorso
                    cammino.append(vicino)

                    # Richiamo ricorsivamente la funzione,
                    # aggiornando il peso totale del percorso
                    ricerca(cammino, peso_totale + peso)

                    # Rimuovo l'ultimo nodo per poter esplorare
                    # altri percorsi alternativi
                    cammino.pop()

        # Provo a iniziare un percorso da ogni nodo del grafo
        for nodo in self.G.nodes():

            # Avvio la ricerca partendo dal nodo corrente
            ricerca([nodo], 0)

        # Restituisco il percorso migliore trovato
        # Se non esistono percorsi validi, restituisco []
        return cammino_migliore