from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta
class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    # TODO
    def get_nodi(anno):
        cnx = DBConnect.get_connection()
        try:
            cursor = cnx.cursor(dictionary=True)
            try:
                query = '''SELECT distinct m.id, citta, nome, superficie, capienza, attivo
                        from magazzino m, rotta r 
                        where r.anno<=%s
                        and (m.id = r.id_magazzino1 
                        or m.id = r.id_magazzino2)
                        '''
                cursor.execute(query, (anno,))

                risultato = []
                for row in cursor:
                    magazzino = Magazzino(row['id'], row['citta'], row['nome'], row['superficie'], row['capienza'], row['attivo'])
                    risultato.append(magazzino)
                return risultato
            finally: cursor.close()
        finally: cnx.close()
    def get_archi(anno):
        cnx = DBConnect.get_connection()
        try:
            cursor = cnx.cursor(dictionary=True)
            try:
                query = '''SELECT id_magazzino1, id_magazzino2, distanza, tipo_strada
                               FROM rotta
                               WHERE anno <= %s'''
                cursor.execute(query, (anno,))

                risultato = []
                for row in cursor:
                    rotta = Rotta(
                        row['id_magazzino1'],
                        row['id_magazzino2'],
                        row['distanza'],
                        row['tipo_strada']
                    )
                    risultato.append(rotta)

                return risultato
            finally:
                cursor.close()
        finally:
            cnx.close()




