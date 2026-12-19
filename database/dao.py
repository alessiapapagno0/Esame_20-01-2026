from database.DB_connect import DBConnect
from model.artist import Artist
from model.collegamenti import Collegamenti

class DAO:
    @staticmethod
    def get_all_artists():

        conn = DBConnect.get_connection()
        result = []
        cursor = conn.cursor(dictionary=True)
        query = """
                   SELECT *
                   FROM artist a
                   """
        cursor.execute(query)
        for row in cursor:
            artist = Artist(id=row['id'], name=row['name'])
            result.append(artist)
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def get_nodi_from_db(min_albums):
        conn = DBConnect.get_connection()
        result = []
        cursor = conn.cursor(dictionary=True)
        query = """
                SELECT a.id, a.name 
                FROM artist a, album b 
                WHERE a.id = b.artist_id 
                GROUP BY a.id
                HAVING COUNT(b.id)>=%s
                """
        cursor.execute(query,(min_albums,))
        for row in cursor:
            artist = Artist(id=row['id'], name=row['name'])
            result.append(artist)
        cursor.close()
        conn.close()
        return result


    @staticmethod
    def get_archi_from_db():
        conn = DBConnect.get_connection()
        result = []
        cursor = conn.cursor(dictionary=True)
        query = """ SELECT a1.artist_id as id1 ,a2.artist_id as id2,COUNT(DISTINCT(t1.genre_id)) as peso
                    FROM track t1,track t2,album a1,album a2
                    WHERE t1.album_id = a1.id AND t2.album_id = a2.id AND t1.genre_id = t2.genre_id AND 
                    a1.artist_id<a2.artist_id 
                    GROUP BY a1.artist_id,a2.artist_id"""
        cursor.execute(query)
        for row in cursor:
            collegamento = Collegamenti(**row)
            result.append(collegamento)
        cursor.close()
        conn.close()
        return result

    def artisti_filtrati_from_db(self,d_min):
        d_min_ms = d_min*60000
        conn = DBConnect.get_connection()
        result = []
        cursor = conn.cursor()
        query = """SELECT a.artist_id
                    FROM album a, track t 
                    WHERE t.album_id = a.id AND milliseconds>=%s """
        cursor.execute(query,(d_min_ms,))
        for row in cursor:
            result.append(row[0])
        cursor.close()
        conn.close()
        return result